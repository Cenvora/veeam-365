//! Failure handling, ported from the Python SDK's test suite (veeam-365-python): logins
//! and refreshes that fail in different ways, concurrent callers, timeouts, and version
//! detection against servers that answer badly or not at all. The core owns this
//! behaviour, so these tests cover the Python and Go bindings too.

use std::time::{Duration, Instant};

use futures::future::join_all;
use serde_json::{Map, Value, json};
use veeam_365_core::{
    Client, Config, Error, KNOWN_VERSIONS, ProbeOptions, detect_api_version, detect_rest_api,
};
use wiremock::matchers::{body_string_contains, header, method, path};
use wiremock::{Mock, MockServer, ResponseTemplate};

const TOKEN: &str = "/v8/token";

fn cfg(uri: &str, timeout_secs: f64) -> Config {
    Config {
        base_url: uri.to_string(),
        username: "svc_account".to_string(),
        password: "s3cret".to_string(),
        api_version: Some("v8".to_string()),
        verify_tls: false,
        ca_pem: None,
        timeout_secs,
        follow_redirects: false,
        max_response_bytes: veeam_365_core::DEFAULT_MAX_RESPONSE_BYTES,
    }
}

fn job(id: &str) -> Map<String, Value> {
    Map::from_iter([("jobId".to_string(), json!(id))])
}

fn token_body(access: &str, refresh: &str) -> Value {
    json!({
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": 3600
    })
}

fn probe(timeout_secs: f64) -> ProbeOptions {
    ProbeOptions {
        verify_tls: false,
        ca_pem: None,
        timeout_secs,
        versions: None,
    }
}

/// A local port with nothing listening on it.
fn closed_port() -> u16 {
    let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
    listener.local_addr().unwrap().port()
}

/// The first password login succeeds with `t1`/`r1`; later ones are up to the test.
async fn mount_first_login(server: &MockServer) {
    Mock::given(method("POST"))
        .and(path(TOKEN))
        .and(body_string_contains("grant_type=password"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t1", "r1")))
        .up_to_n_times(1)
        .expect(1)
        .mount(server)
        .await;
}

/// `GET /v8/Jobs/j1` refuses `t1`, as after a server restart.
async fn mount_t1_revoked(server: &MockServer) {
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t1"))
        .respond_with(ResponseTemplate::new(401))
        .mount(server)
        .await;
}

async fn mount_refresh(server: &MockServer, response: ResponseTemplate) {
    Mock::given(method("POST"))
        .and(path(TOKEN))
        .and(body_string_contains("grant_type=refresh_token"))
        .respond_with(response)
        .expect(1)
        .mount(server)
        .await;
}

/// Password logins after the first one hand out `t2`.
async fn mount_second_login(server: &MockServer) {
    Mock::given(method("POST"))
        .and(path(TOKEN))
        .and(body_string_contains("grant_type=password"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t2", "r2")))
        .expect(1)
        .mount(server)
        .await;
}

async fn mount_t2_works(server: &MockServer) {
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t2"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "j1" })))
        .expect(1)
        .mount(server)
        .await;
}

// ------------------------------------------------------------------- logging in

#[tokio::test]
async fn refused_login_is_an_auth_error_with_the_servers_message() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path(TOKEN))
        .respond_with(ResponseTemplate::new(400).set_body_json(json!({
            "error": "invalid_grant",
            "error_description": "The user name or password is incorrect."
        })))
        .expect(1)
        .mount(&server)
        .await;

    let err = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap_err();
    match err {
        Error::Auth { status, message } => {
            assert_eq!(status, 400);
            assert!(message.contains("password is incorrect"), "{message}");
        }
        other => panic!("expected Auth, got {other:?}"),
    }
}

#[tokio::test]
async fn unreachable_server_is_a_transport_error() {
    let url = format!("http://127.0.0.1:{}", closed_port());
    let err = Client::connect(cfg(&url, 5.0)).await.unwrap_err();
    assert!(matches!(err, Error::Transport(_)), "got {err:?}");
}

#[tokio::test]
async fn timeout_must_be_positive() {
    for bad in [0.0, -1.0, f64::NAN] {
        let err = Client::connect(cfg("http://127.0.0.1:1", bad))
            .await
            .unwrap_err();
        assert!(matches!(err, Error::Config(_)), "{bad}: got {err:?}");
    }
}

// ------------------------------------------------------------------- refreshing

/// VB365 answers a dead refresh token with a bare 401; that still means "log in again".
#[tokio::test]
async fn refresh_refused_with_an_empty_body_falls_back_to_the_password() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    mount_refresh(&server, ResponseTemplate::new(401)).await;
    mount_second_login(&server).await;
    mount_t1_revoked(&server).await;
    mount_t2_works(&server).await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    let got = client.call("Job_GetById", &job("j1"), None).await.unwrap();
    assert_eq!(got["id"], json!("j1"));
}

/// A refresh that fails on the server side is retried with the password, after a pause.
#[tokio::test]
async fn refresh_server_error_falls_back_to_the_password() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    mount_refresh(&server, ResponseTemplate::new(500)).await;
    mount_second_login(&server).await;
    mount_t1_revoked(&server).await;
    mount_t2_works(&server).await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    client.call("Job_GetById", &job("j1"), None).await.unwrap();
}

#[tokio::test]
async fn refused_refresh_then_refused_password_is_an_auth_error() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    mount_refresh(
        &server,
        ResponseTemplate::new(400).set_body_json(json!({ "message": "Refresh token is invalid" })),
    )
    .await;
    Mock::given(method("POST"))
        .and(path(TOKEN))
        .and(body_string_contains("grant_type=password"))
        .respond_with(
            ResponseTemplate::new(401).set_body_json(json!({ "message": "Password changed" })),
        )
        .expect(1)
        .mount(&server)
        .await;
    mount_t1_revoked(&server).await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    match err {
        Error::Auth { status, message } => {
            assert_eq!((status, message.as_str()), (401, "Password changed"));
        }
        other => panic!("expected Auth, got {other:?}"),
    }
}

/// A refresh that never answers says nothing about the credentials, so the password is
/// not sent again.
#[tokio::test]
async fn transport_error_during_refresh_does_not_fall_back_to_the_password() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    mount_refresh(
        &server,
        ResponseTemplate::new(200)
            .set_body_json(token_body("t2", "r2"))
            .set_delay(Duration::from_secs(5)),
    )
    .await;
    mount_t1_revoked(&server).await;

    let client = Client::connect(cfg(&server.uri(), 0.5)).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Transport(_)), "got {err:?}");
    // A password fallback would find the one login mock used up (404, an Auth error),
    // so getting the Transport error shows no fallback was tried.
}

/// Many calls that meet the same revoked token refresh it once, not once each.
#[tokio::test]
async fn concurrent_calls_share_one_refresh() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    mount_refresh(
        &server,
        ResponseTemplate::new(200).set_body_json(token_body("t2", "r2")),
    )
    .await;
    mount_t1_revoked(&server).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t2"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "j1" })))
        .expect(8)
        .mount(&server)
        .await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    let params = job("j1");
    let results = join_all((0..8).map(|_| client.call("Job_GetById", &params, None))).await;
    for result in results {
        assert_eq!(result.unwrap()["id"], json!("j1"));
    }
}

// ------------------------------------------------------------------- calls

/// Only a 401 is retried (once, after a refresh). Anything else reaches the caller as
/// it is, with the documented error body, and the operation is sent exactly once.
#[tokio::test]
async fn errors_other_than_401_are_not_retried() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(500).set_body_json(json!({
            "errorCode": "UnexpectedError", "message": "boom"
        })))
        .expect(1)
        .mount(&server)
        .await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    match err {
        Error::Api {
            status,
            code,
            message,
            body,
        } => {
            assert_eq!(
                (status, code.as_str(), message.as_str()),
                (500, "UnexpectedError", "boom")
            );
            assert_eq!(body.unwrap()["errorCode"], json!("UnexpectedError"));
        }
        other => panic!("expected Api, got {other:?}"),
    }
}

#[tokio::test]
async fn undecodable_response_is_an_error_and_not_retried() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(200).set_body_string("<html>proxy login</html>"))
        .expect(1)
        .mount(&server)
        .await;

    let client = Client::connect(cfg(&server.uri(), 30.0)).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Json(_)), "got {err:?}");
}

#[tokio::test]
async fn slow_response_hits_the_timeout() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(
            ResponseTemplate::new(200)
                .set_body_json(json!({ "id": "j1" }))
                .set_delay(Duration::from_secs(5)),
        )
        .expect(1)
        .mount(&server)
        .await;

    let client = Client::connect(cfg(&server.uri(), 0.5)).await.unwrap();
    let started = Instant::now();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Transport(_)), "got {err:?}");
    assert!(
        started.elapsed() < Duration::from_secs(3),
        "{:?}",
        started.elapsed()
    );
}

// ------------------------------------------------------------------- discovery

fn instance(version: &str) -> String {
    format!("/{version}/ServiceInstance")
}

async fn mount_instance(server: &MockServer, version: &str, response: ResponseTemplate) {
    Mock::given(method("GET"))
        .and(path(instance(version)))
        .respond_with(response)
        .mount(server)
        .await;
}

fn known() -> Vec<String> {
    let mut versions = KNOWN_VERSIONS.to_vec();
    versions.sort();
    versions.iter().map(ToString::to_string).collect()
}

/// VB365 answers `ServiceInstance` only after login, so a 401 or 403 still shows the
/// route exists.
#[tokio::test]
async fn any_routed_status_counts_as_served() {
    for status in [200u16, 401, 403] {
        let server = MockServer::start().await;
        for v in known() {
            mount_instance(&server, &v, ResponseTemplate::new(status)).await;
        }
        let found = detect_api_version(&server.uri(), &probe(5.0))
            .await
            .unwrap();
        assert_eq!(
            found,
            KNOWN_VERSIONS.iter().copied().max(),
            "status {status}"
        );
    }
}

#[tokio::test]
async fn returns_none_when_no_version_answers() {
    let server = MockServer::start().await;
    for v in known() {
        mount_instance(&server, &v, ResponseTemplate::new(404)).await;
    }
    let found = detect_api_version(&server.uri(), &probe(5.0))
        .await
        .unwrap();
    assert_eq!(found, None);
}

#[tokio::test]
async fn probes_only_the_versions_this_build_knows() {
    let server = MockServer::start().await;
    detect_api_version(&server.uri(), &probe(5.0))
        .await
        .unwrap();

    let requests = server.received_requests().await.unwrap();
    let mut seen: Vec<String> = requests.iter().map(|r| r.url.path().to_string()).collect();
    seen.sort();
    let mut expected: Vec<String> = known().iter().map(|v| instance(v)).collect();
    expected.sort();
    assert_eq!(seen, expected);
}

#[tokio::test]
async fn returns_none_when_the_server_is_unreachable() {
    let url = format!("http://127.0.0.1:{}", closed_port());
    let found = detect_api_version(&url, &probe(5.0)).await.unwrap();
    assert_eq!(found, None);
}

/// Probes run at once, so detection takes about one timeout, however many versions.
#[tokio::test]
async fn returns_none_when_every_probe_times_out() {
    let server = MockServer::start().await;
    for v in known() {
        mount_instance(
            &server,
            &v,
            ResponseTemplate::new(200).set_delay(Duration::from_secs(5)),
        )
        .await;
    }
    let started = Instant::now();
    let found = detect_api_version(&server.uri(), &probe(0.5))
        .await
        .unwrap();
    assert_eq!(found, None);
    assert!(
        started.elapsed() < Duration::from_secs(3),
        "{:?}",
        started.elapsed()
    );
}

#[tokio::test]
async fn a_failing_probe_does_not_hide_the_others() {
    let versions = known();
    let (newest, rest) = versions.split_last().unwrap();
    let (second, older) = rest.split_last().unwrap();

    let server = MockServer::start().await;
    mount_instance(&server, newest, ResponseTemplate::new(500)).await;
    mount_instance(
        &server,
        second,
        ResponseTemplate::new(200).set_delay(Duration::from_secs(5)),
    )
    .await;
    for v in older {
        mount_instance(&server, v, ResponseTemplate::new(200)).await;
    }
    let found = detect_api_version(&server.uri(), &probe(0.5))
        .await
        .unwrap();
    assert_eq!(found.map(|v| v.to_string()), older.last().cloned());
}

#[tokio::test]
async fn detect_rest_api_returns_none_when_no_port_answers() {
    let ports = [closed_port(), closed_port()];
    let found = detect_rest_api("127.0.0.1", &ports, &probe(5.0))
        .await
        .unwrap();
    assert_eq!(found, None);
}

/// `GET /v8/Jobs/j1` answers 302 to `target`, after a normal login.
async fn mount_redirect(front: &MockServer, target: &MockServer) {
    mount_first_login(front).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(
            ResponseTemplate::new(302)
                .insert_header("location", format!("{}/internal", target.uri())),
        )
        .mount(front)
        .await;
}

/// Redirects are refused by default: the target must never see a request.
#[tokio::test]
async fn redirects_are_not_followed_by_default() {
    let target = MockServer::start().await;
    Mock::given(method("GET"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "j1" })))
        .expect(0)
        .mount(&target)
        .await;
    let front = MockServer::start().await;
    mount_redirect(&front, &target).await;
    let client = Client::connect(cfg(&front.uri(), 5.0)).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Api { status: 302, .. }), "got {err:?}");
}

/// A response over the limit fails fast instead of being buffered.
#[tokio::test]
async fn oversized_responses_are_refused() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(200).set_body_string("x".repeat(4096)))
        .mount(&server)
        .await;
    let config = Config {
        max_response_bytes: 1024,
        ..cfg(&server.uri(), 5.0)
    };
    let client = Client::connect(config).await.unwrap();
    let err = client
        .call("Job_GetById", &job("j1"), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::TooLarge(1024)), "got {err:?}");
}

/// Zero lifts the limit.
#[tokio::test]
async fn zero_max_response_bytes_means_no_limit() {
    let server = MockServer::start().await;
    mount_first_login(&server).await;
    let big = json!({ "id": "j1", "pad": "x".repeat(4096) });
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(200).set_body_json(big))
        .mount(&server)
        .await;
    let config = Config {
        max_response_bytes: 0,
        ..cfg(&server.uri(), 5.0)
    };
    let client = Client::connect(config).await.unwrap();
    client.call("Job_GetById", &job("j1"), None).await.unwrap();
}
