use std::fmt;
use std::time::{Duration, Instant};

use reqwest::{Method, StatusCode};
use serde::Deserialize;
use serde_json::value::RawValue;
use serde_json::{Map, Value};
use tokio::sync::Mutex;
use url::Url;

use crate::discovery::{build_http, parse_base, served_versions};
use crate::generated::KNOWN_VERSIONS;
use crate::operation::{BodyKind, Operation, ParamLocation, ResponseKind};
use crate::{ApiVersion, Error, Result};

/// Refresh the access token this long before VB365 says it expires.
const EXPIRY_MARGIN: Duration = Duration::from_secs(60);
/// After a failed token grant, wait this long before posting to `/token` again, unless
/// the server's `Retry-After` asks for longer. VB365 admits one `/token` call per second
/// per client IP, so without a pause every queued call would spend that quota at once.
const GRANT_COOLDOWN: Duration = Duration::from_secs(2);

/// The longest `Retry-After` honoured, so a bad header cannot stall the client for ever.
const MAX_RETRY_AFTER: Duration = Duration::from_secs(300);

/// Pause between a refused refresh grant and the password grant that follows it, so the
/// second `/token` post does not hit VB365's one-per-second limit.
const FALLBACK_PAUSE: Duration = Duration::from_millis(1100);
/// Page size for [`Client::call_all`] when the caller sets none (the server allows 10,000).
const DEFAULT_PAGE: u64 = 1000;

/// How to reach and log in to one VB365 server.
#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Config {
    /// e.g. `https://vb365.example.com:4443`
    pub base_url: String,
    pub username: String,
    pub password: String,
    /// `None` detects the newest version both sides speak.
    #[serde(default)]
    pub api_version: Option<String>,
    /// Verify the server's TLS certificate (VB365 ships a self-signed one).
    #[serde(default = "yes")]
    pub verify_tls: bool,
    /// Extra PEM CA certificate(s) to trust, e.g. the VB365 server's own.
    #[serde(default)]
    pub ca_pem: Option<String>,
    /// Per-request timeout in seconds.
    #[serde(default = "default_timeout")]
    pub timeout_secs: f64,
    /// Follow HTTP redirects. Off by default: a redirect can send the client (and its
    /// error text) to a host the caller never named. Turn on only for a trusted server.
    #[serde(default)]
    pub follow_redirects: bool,
    /// Largest response body accepted, in bytes; `0` means no limit.
    #[serde(default = "default_max_response_bytes")]
    pub max_response_bytes: u64,
}

/// 16 MiB: far above any VB365 page, far below what could exhaust memory.
pub const DEFAULT_MAX_RESPONSE_BYTES: u64 = 16 << 20;

fn default_max_response_bytes() -> u64 {
    DEFAULT_MAX_RESPONSE_BYTES
}

fn yes() -> bool {
    true
}
fn default_timeout() -> f64 {
    30.0
}

impl fmt::Debug for Config {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Config")
            .field("base_url", &self.base_url)
            .field("username", &self.username)
            .field("password", &"<redacted>")
            .field("api_version", &self.api_version)
            .field("verify_tls", &self.verify_tls)
            .finish_non_exhaustive()
    }
}

struct Token {
    access: String,
    refresh: Option<String>,
    expires_at: Instant,
}

#[derive(Deserialize)]
struct TokenResponse {
    access_token: String,
    #[serde(default)]
    refresh_token: Option<String>,
    #[serde(default)]
    expires_in: Option<u64>,
}

/// An authenticated client bound to one server and one negotiated API version.
///
/// Cheap to share: wrap it in an `Arc` and call it from many tasks. Token refresh is
/// serialised, so concurrent callers refresh once.
pub struct Client {
    http: reqwest::Client,
    base: Url,
    version: ApiVersion,
    username: String,
    password: String,
    max_response_bytes: u64,
    token: Mutex<TokenSlot>,
}

#[derive(Default)]
struct TokenSlot {
    token: Option<Token>,
    /// No `/token` posts before this instant (set after a failed grant).
    cooldown_until: Option<Instant>,
}

impl fmt::Debug for Client {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Client")
            .field("base", &self.base.as_str())
            .field("version", &self.version.to_string())
            .finish_non_exhaustive()
    }
}

impl Client {
    /// Build the HTTP client, settle the API version and log in.
    pub async fn connect(config: Config) -> Result<Self> {
        let base = parse_base(&config.base_url)?;
        let http = build_http(
            config.verify_tls,
            config.ca_pem.as_deref(),
            config.timeout_secs,
            config.follow_redirects,
        )?;
        let version = match config.api_version.as_deref() {
            Some(v) => v.parse()?,
            None => detect_version(&http, &base).await?,
        };
        let client = Self {
            http,
            base,
            version,
            username: config.username,
            password: config.password,
            max_response_bytes: config.max_response_bytes,
            token: Mutex::new(TokenSlot::default()),
        };
        client.access_token().await?;
        Ok(client)
    }

    pub fn api_version(&self) -> ApiVersion {
        self.version
    }

    /// Call one operation. `params` holds path and query parameters by wire name or
    /// snake_case name; `body` is the JSON (or form) request body.
    pub async fn call(
        &self,
        op: &str,
        params: &Map<String, Value>,
        body: Option<&Value>,
    ) -> Result<Value> {
        let raw = self.call_raw(op, params, body).await?;
        Ok(serde_json::from_slice(&raw)?)
    }

    /// Like [`call`](Self::call), but returns the response body as checked JSON bytes
    /// (`null` when the operation returns nothing), so a wrapper can hand them on
    /// without building and re-encoding a [`Value`].
    pub async fn call_raw(
        &self,
        op: &str,
        params: &Map<String, Value>,
        body: Option<&Value>,
    ) -> Result<Vec<u8>> {
        let op = Operation::find(op).ok_or_else(|| Error::UnknownOperation(op.to_string()))?;
        let req = self.prepare(op, params, body)?;
        let token = self.access_token().await?;
        let resp = self.send(&req, &token).await?;
        let resp = if resp.status() == StatusCode::UNAUTHORIZED {
            // The token was revoked or the server restarted: refresh once and retry.
            self.expire(&token).await;
            let token = self.access_token().await?;
            let resp = self.send(&req, &token).await?;
            if resp.status() == StatusCode::UNAUTHORIZED {
                // A token minted a moment ago was refused: not a credentials problem.
                let message = match api_error(resp, self.max_response_bytes).await {
                    Error::Api { message, .. } => message,
                    other => other.to_string(),
                };
                return Err(Error::Session { message });
            }
            resp
        } else {
            resp
        };
        read_response(op, resp, self.max_response_bytes).await
    }

    /// Call a paginated operation and return every item of every page.
    pub async fn call_all(&self, op_name: &str, params: &Map<String, Value>) -> Result<Vec<Value>> {
        let raw = self.call_all_raw(op_name, params).await?;
        Ok(serde_json::from_slice(&raw)?)
    }

    /// Like [`call_all`](Self::call_all), but returns the items as one JSON array in bytes,
    /// copied from the pages without building a [`Value`] for each.
    pub async fn call_all_raw(
        &self,
        op_name: &str,
        params: &Map<String, Value>,
    ) -> Result<Vec<u8>> {
        /// The parts of a page `call_all_raw` reads; items stay unparsed.
        #[derive(Deserialize)]
        struct Page<'a> {
            #[serde(borrow)]
            results: Option<&'a RawValue>,
            // Loose types: an odd limit or setId must not cost the page its results.
            limit: Option<Value>,
            #[serde(rename = "setId")]
            set_id: Option<Value>,
        }
        let op =
            Operation::find(op_name).ok_or_else(|| Error::UnknownOperation(op_name.to_string()))?;
        if !op.is_paginated() {
            return Err(Error::Config(format!("{} is not paginated", op.id)));
        }
        let mut params = params.clone();
        let page = params
            .get("limit")
            .and_then(Value::as_u64)
            .unwrap_or(DEFAULT_PAGE)
            .max(1);
        params.insert("limit".into(), page.into());
        let mut offset = params.get("offset").and_then(Value::as_u64).unwrap_or(0);
        let mut items = b"[".to_vec();
        let mut first = true;
        loop {
            params.insert("offset".into(), offset.into());
            let raw = self.call_raw(op.id, &params, None).await?;
            let result: Option<Page<'_>> = serde_json::from_slice(&raw).ok();
            let results: Vec<&RawValue> = match result.as_ref().and_then(|r| r.results) {
                Some(r) if r.get().starts_with('[') => serde_json::from_str(r.get())?,
                _ => {
                    return Err(Error::Unsupported(format!(
                        "{} response has no results array",
                        op.id
                    )));
                }
            };
            for item in &results {
                if !first {
                    items.push(b',');
                }
                first = false;
                items.extend_from_slice(item.get().as_bytes());
            }
            let got = results.len() as u64;
            offset += got;
            // Pages carry no total. A short page is the last one, measured against the
            // limit the server echoes back, since it may cap ours (missing or 0: ours).
            let limit = result
                .as_ref()
                .and_then(|r| r.limit.as_ref())
                .and_then(Value::as_u64)
                .filter(|&l| l > 0)
                .unwrap_or(page);
            if got == 0 || got < limit {
                items.push(b']');
                return Ok(items);
            }
            // Later pages reuse the server's cached result set when it offers one.
            if op.param("setId").is_some()
                && let Some(set_id) = result
                    .as_ref()
                    .and_then(|r| r.set_id.clone())
                    .filter(|v| !v.is_null())
            {
                params.insert("setId".into(), set_id);
            }
        }
    }

    /// Revoke the session on the server (API v7+; v6 has no logout, so the token is just
    /// dropped). The client is unusable afterwards.
    pub async fn logout(&self) -> Result<()> {
        let token = self.token.lock().await.token.take();
        if let Some(token) = token
            && self.version >= ApiVersion::new(7)
        {
            let url = self.url("/token/logout")?;
            let resp = self
                .http
                .post(url)
                .bearer_auth(&token.access)
                .send()
                .await?;
            if !resp.status().is_success() {
                return Err(api_error(resp, self.max_response_bytes).await);
            }
        }
        Ok(())
    }

    // ----------------------------------------------------------------- requests

    fn prepare(
        &self,
        op: &'static Operation,
        params: &Map<String, Value>,
        body: Option<&Value>,
    ) -> Result<Prepared> {
        if !op.available_in(self.version) {
            return Err(not_in_version(op.id.to_string(), op.since, self.version));
        }
        let mut path = op.path_for(self.version).to_string();
        let mut query = Vec::new();
        for (key, value) in params {
            let p = op.param(key).ok_or_else(|| Error::UnknownParam {
                op: op.id,
                param: key.clone(),
            })?;
            if value.is_null() {
                continue;
            }
            if !p.available_in(self.version) {
                return Err(not_in_version(
                    format!("{}({})", op.id, p.name),
                    p.since,
                    self.version,
                ));
            }
            match p.location {
                ParamLocation::Path => {
                    let text = scalar(value).ok_or_else(|| {
                        Error::Config(format!(
                            "{}: path parameter {} must be a scalar",
                            op.id, p.name
                        ))
                    })?;
                    let encoded: String =
                        url::form_urlencoded::byte_serialize(text.as_bytes()).collect();
                    path = path.replace(&format!("{{{}}}", p.name), &encoded.replace('+', "%20"));
                }
                ParamLocation::Query => match value {
                    Value::Array(items) => {
                        for item in items {
                            query.push((p.name, scalar(item).unwrap_or_else(|| item.to_string())));
                        }
                    }
                    other => {
                        query.push((p.name, scalar(other).unwrap_or_else(|| other.to_string())))
                    }
                },
            }
        }
        if let Some(missing) = op.params.iter().find(|p| {
            p.location == ParamLocation::Path && path.contains(&format!("{{{}}}", p.name))
        }) {
            return Err(Error::MissingArgument {
                op: op.id,
                what: format!("path parameter {}", missing.snake),
            });
        }
        for p in op
            .params
            .iter()
            .filter(|p| p.required && p.location == ParamLocation::Query)
        {
            if !query.iter().any(|(name, _)| *name == p.name) {
                return Err(Error::MissingArgument {
                    op: op.id,
                    what: format!("query parameter {}", p.snake),
                });
            }
        }
        match (op.body, body) {
            (BodyKind::Binary | BodyKind::Multipart, _) => {
                return Err(Error::Unsupported(format!(
                    "{} (binary/multipart request body)",
                    op.id
                )));
            }
            (BodyKind::None, Some(_)) => {
                return Err(Error::Config(format!("{} takes no request body", op.id)));
            }
            (_, Some(_)) if !op.takes_body_in(self.version) => {
                if self.version < op.body_since {
                    return Err(not_in_version(
                        format!("{}(body)", op.id),
                        op.body_since,
                        self.version,
                    ));
                }
                return Err(Error::Config(format!(
                    "{} takes no request body after API {}; this server speaks {}",
                    op.id, op.body_until, self.version
                )));
            }
            (BodyKind::Json | BodyKind::Form, None)
                if op.body_required && op.takes_body_in(self.version) =>
            {
                return Err(Error::MissingArgument {
                    op: op.id,
                    what: "request body".into(),
                });
            }
            _ => {}
        }
        if op.response == ResponseKind::Binary {
            return Err(Error::Unsupported(format!("{} (binary response)", op.id)));
        }
        let method = Method::from_bytes(op.method.as_bytes())
            .map_err(|_| Error::Unsupported(op.method.into()))?;
        let mut url = self.url(&path)?;
        if !query.is_empty() {
            url.query_pairs_mut()
                .extend_pairs(query.iter().map(|(k, v)| (*k, v.as_str())));
        }
        Ok(Prepared {
            method,
            url,
            body_kind: op.body,
            body: body.cloned(),
        })
    }

    async fn send(&self, req: &Prepared, token: &str) -> Result<reqwest::Response> {
        let mut builder = self
            .http
            .request(req.method.clone(), req.url.clone())
            .bearer_auth(token);
        builder = match (&req.body_kind, &req.body) {
            (BodyKind::Json, Some(body)) => builder.json(body),
            (BodyKind::Form, Some(body)) => builder.form(body),
            _ => builder,
        };
        Ok(builder.send().await?)
    }

    /// `path` (as the operation table has it, e.g. `/Jobs`) under the negotiated `/vN`.
    fn url(&self, path: &str) -> Result<Url> {
        let mut url = self.base.clone();
        url.set_path(&format!(
            "{}{}{}",
            self.base.path().trim_end_matches('/'),
            self.version.prefix(),
            path
        ));
        Ok(url)
    }

    // ----------------------------------------------------------------- auth

    /// A valid access token, logging in or refreshing first if needed.
    async fn access_token(&self) -> Result<String> {
        let mut slot = self.token.lock().await;
        if let Some(t) = slot.token.as_ref()
            && Instant::now() + EXPIRY_MARGIN < t.expires_at
        {
            return Ok(t.access.clone());
        }
        if let Some(until) = slot.cooldown_until
            && Instant::now() < until
        {
            return Err(Error::Api {
                status: 429,
                code: String::new(),
                message: "waiting before logging in again after a failed login".into(),
                body: None,
            });
        }
        match self.fresh_token(slot.token.as_ref()).await {
            Ok(token) => {
                let access = token.access.clone();
                slot.token = Some(token);
                slot.cooldown_until = None;
                Ok(access)
            }
            Err((err, retry_after)) => {
                // A refused refresh token is never offered again; one that only met a
                // network error or a "slow down" is still good.
                let refused = !matches!(err, Error::Transport(_) | Error::Json(_))
                    && err.status() != Some(429);
                if refused && let Some(t) = slot.token.as_mut() {
                    t.refresh = None;
                }
                slot.cooldown_until = Some(
                    Instant::now() + retry_after.unwrap_or(GRANT_COOLDOWN).max(GRANT_COOLDOWN),
                );
                Err(err)
            }
        }
    }

    /// Refresh `current`'s token, or log in with the password when there is no refresh
    /// token or the server refused it. VB365 answers an unknown refresh token (after a
    /// restart, say) with a 500, so any answer but "slow down" falls back to the password;
    /// a network error is returned as is, since re-sending the password would not help.
    async fn fresh_token(
        &self,
        current: Option<&Token>,
    ) -> std::result::Result<Token, (Error, Option<Duration>)> {
        if let Some(refresh) = current.and_then(|t| t.refresh.as_deref()) {
            match self
                .grant(&[("grant_type", "refresh_token"), ("refresh_token", refresh)])
                .await
            {
                Ok(t) => return Ok(t),
                Err((e @ (Error::Transport(_) | Error::Json(_)), after)) => return Err((e, after)),
                Err((e, after)) if e.status() == Some(429) => return Err((e, after)),
                Err(_) => tokio::time::sleep(FALLBACK_PAUSE).await,
            }
        }
        self.grant(&[
            ("grant_type", "password"),
            ("username", &self.username),
            ("password", &self.password),
        ])
        .await
    }

    /// Mark `used` expired so the next caller refreshes, unless someone already has.
    async fn expire(&self, used: &str) {
        let mut slot = self.token.lock().await;
        if let Some(t) = slot.token.as_mut()
            && t.access == used
        {
            t.expires_at = Instant::now();
        }
    }

    async fn grant(
        &self,
        form: &[(&str, &str)],
    ) -> std::result::Result<Token, (Error, Option<Duration>)> {
        let mut form = form.to_vec();
        if self.version >= ApiVersion::new(7) {
            // Without this, v7+ also expects an antiforgery cookie/header pair on every
            // call, which only a browser session needs.
            form.push(("disable_antiforgery_token", "true"));
        }
        let resp = self
            .http
            .post(self.url("/token").map_err(|e| (e, None))?)
            .form(&form)
            .send()
            .await
            .map_err(|e| (Error::from(e), None))?;
        let status = resp.status();
        let retry_after = resp
            .headers()
            .get(reqwest::header::RETRY_AFTER)
            .and_then(|v| v.to_str().ok())
            .and_then(|v| v.trim().parse::<u64>().ok())
            .map(|secs| Duration::from_secs(secs).min(MAX_RETRY_AFTER));
        // An overloaded or restarting server says nothing about the credentials.
        if status.is_server_error() || status == StatusCode::TOO_MANY_REQUESTS {
            return Err((api_error(resp, self.max_response_bytes).await, retry_after));
        }
        if !status.is_success() {
            let message = match api_error(resp, self.max_response_bytes).await {
                Error::Api { message, .. } => message,
                other => other.to_string(),
            };
            return Err((
                Error::Auth {
                    status: status.as_u16(),
                    message,
                },
                retry_after,
            ));
        }
        let body = read_capped(resp, self.max_response_bytes)
            .await
            .map_err(|e| (e, None))?;
        let t: TokenResponse = serde_json::from_slice(&body).map_err(|e| (Error::from(e), None))?;
        Ok(Token {
            access: t.access_token,
            refresh: t.refresh_token,
            expires_at: Instant::now() + Duration::from_secs(t.expires_in.unwrap_or(900)),
        })
    }
}

struct Prepared {
    method: Method,
    url: Url,
    body_kind: BodyKind,
    body: Option<Value>,
}

/// The newest version this build knows that the server also serves (see
/// [`crate::discovery`] for how a version is probed).
async fn detect_version(http: &reqwest::Client, base: &Url) -> Result<ApiVersion> {
    let (served, error) = served_versions(http, base).await;
    if let Some(v) = served.into_iter().max() {
        return Ok(v);
    }
    Err(Error::VersionDetection(match error {
        Some(e) => e.to_string(),
        None => format!(
            "server serves none of {}; set api_version explicitly",
            KNOWN_VERSIONS
                .iter()
                .map(ToString::to_string)
                .collect::<Vec<_>>()
                .join(", ")
        ),
    }))
}

/// Read a body, refusing one longer than `max` bytes (`0` = no limit) without buffering it.
async fn read_capped(mut resp: reqwest::Response, max: u64) -> Result<Vec<u8>> {
    if max > 0 && resp.content_length().is_some_and(|n| n > max) {
        return Err(Error::TooLarge(max));
    }
    let mut out = Vec::new();
    while let Some(chunk) = resp.chunk().await? {
        if max > 0 && (out.len() as u64).saturating_add(chunk.len() as u64) > max {
            return Err(Error::TooLarge(max));
        }
        out.extend_from_slice(&chunk);
    }
    Ok(out)
}

async fn read_response(op: &Operation, resp: reqwest::Response, max: u64) -> Result<Vec<u8>> {
    if !resp.status().is_success() {
        return Err(api_error(resp, max).await);
    }
    let bytes = read_capped(resp, max).await?;
    if bytes.is_empty() || op.response == ResponseKind::Empty {
        return Ok(b"null".to_vec());
    }
    // Check the body is JSON without building it, so bad bodies still fail here.
    serde_json::from_slice::<serde::de::IgnoredAny>(&bytes)?;
    Ok(bytes)
}

async fn api_error(resp: reqwest::Response, max: u64) -> Error {
    let status = resp.status().as_u16();
    // An oversized error body is cut off, not trusted: keep what fits the limit.
    let text = match read_capped(resp, max).await {
        Ok(b) => String::from_utf8_lossy(&b).into_owned(),
        Err(_) => String::new(),
    };
    let parsed: Option<Value> = serde_json::from_str(&text).ok();
    let field = |k: &str| {
        parsed
            .as_ref()
            .and_then(|v| v.get(k))
            .and_then(Value::as_str)
            .map(str::to_string)
    };
    Error::Api {
        status,
        code: field("errorCode").unwrap_or_default(),
        message: field("message")
            .or_else(|| field("error_description"))
            .unwrap_or_else(|| text.chars().take(500).collect()),
        body: parsed,
    }
}

fn not_in_version(what: String, since: ApiVersion, server: ApiVersion) -> Error {
    Error::NotInVersion {
        what,
        since: since.to_string(),
        server: server.to_string(),
    }
}

fn scalar(v: &Value) -> Option<String> {
    match v {
        Value::String(s) => Some(s.clone()),
        Value::Number(n) => Some(n.to_string()),
        Value::Bool(b) => Some(b.to_string()),
        _ => None,
    }
}
