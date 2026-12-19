//! Integration tests for `veeam_365_core` against a mocked VB365 REST API.

use serde_json::{Map, Value, json};
use veeam_365_core::{Client, Config, Error};
use wiremock::matchers::{body_string_contains, header, method, path, query_param};
use wiremock::{Mock, MockServer, ResponseTemplate};

fn cfg(uri: &str, version: Option<&str>) -> Config {
    Config {
        base_url: uri.to_string(),
        username: "svc_account".to_string(),
        password: "s3cret".to_string(),
        api_version: version.map(str::to_string),
        verify_tls: false,
        ca_pem: None,
        timeout_secs: 30.0,
        follow_redirects: false,
        max_response_bytes: veeam_365_core::DEFAULT_MAX_RESPONSE_BYTES,
    }
}

fn params(pairs: &[(&str, Value)]) -> Map<String, Value> {
    pairs
        .iter()
        .map(|(name, value)| ((*name).to_string(), value.clone()))
        .collect()
}

fn token_body(access: &str, refresh: &str) -> Value {
    json!({
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
        "expires_in": 3600
    })
}

/// Every client starts with a token grant at `/{version}/token`.
async fn mount_token(server: &MockServer, version: &str, token: &str) {
    Mock::given(method("POST"))
        .and(path(format!("/{version}/token")))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body(token, "r1")))
        .expect(1..)
        .mount(server)
        .await;
}

async fn client(server: &MockServer, version: &str) -> Client {
    Client::connect(cfg(&server.uri(), Some(version)))
        .await
        .unwrap()
}

#[tokio::test]
async fn connect_detects_newest_version() {
    let server = MockServer::start().await;

    // v6 and v7 answer (401 without a token), v8 does not exist on this server.
    for (probe, status) in [
        ("/v6/ServiceInstance", 401u16),
        ("/v7/ServiceInstance", 401),
        ("/v8/ServiceInstance", 404),
    ] {
        Mock::given(method("GET"))
            .and(path(probe))
            .respond_with(ResponseTemplate::new(status))
            .expect(..=1)
            .mount(&server)
            .await;
    }
    mount_token(&server, "v7", "t1").await;

    let client = Client::connect(cfg(&server.uri(), None)).await.unwrap();
    assert_eq!(client.api_version().to_string(), "v7");
}

#[tokio::test]
async fn login_disables_antiforgery_from_v7() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=password"))
        .and(body_string_contains("username=svc_account"))
        .and(body_string_contains("disable_antiforgery_token=true"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t1", "r1")))
        .expect(1)
        .mount(&server)
        .await;
    client(&server, "v8").await;
}

#[tokio::test]
async fn login_v6_omits_antiforgery() {
    let server = MockServer::start().await;
    mount_token(&server, "v6", "t1").await;
    client(&server, "v6").await;

    let requests = server.received_requests().await.unwrap();
    let body = String::from_utf8_lossy(&requests[0].body);
    assert!(body.contains("grant_type=password"), "body: {body}");
    assert!(!body.contains("disable_antiforgery_token"), "body: {body}");
}

#[tokio::test]
async fn call_prefixes_version_and_sends_bearer() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;

    Mock::given(method("GET"))
        .and(path("/v8/Jobs/a%20b%2Fc"))
        .and(header("authorization", "Bearer t1"))
        .respond_with(
            ResponseTemplate::new(200).set_body_json(json!({ "id": "a b/c", "name": "nightly" })),
        )
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let job = client
        .call("Job_GetById", &params(&[("jobId", json!("a b/c"))]), None)
        .await
        .unwrap();
    assert_eq!(job["id"], json!("a b/c"));
    assert_eq!(job["name"], json!("nightly"));
}

#[tokio::test]
async fn snake_case_names_work() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;

    Mock::given(method("GET"))
        .and(path("/v8/Jobs"))
        .and(query_param("organizationId", "org-1"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({
            "offset": 0, "limit": 30, "results": [{ "id": "job-1" }]
        })))
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let res = client
        .call(
            "job_get",
            &params(&[("organization_id", json!("org-1"))]),
            None,
        )
        .await
        .unwrap();
    assert!(res.to_string().contains("job-1"), "unexpected body: {res}");
}

#[tokio::test]
async fn moved_operation_uses_the_versions_path() {
    // Job_Add moved from /Organizations/{organizationId}/Jobs (v6, v7) to /Jobs (v8).
    let server = MockServer::start().await;
    mount_token(&server, "v7", "t1").await;
    Mock::given(method("POST"))
        .and(path("/v7/Organizations/org-1/Jobs"))
        .respond_with(ResponseTemplate::new(201).set_body_json(json!({ "id": "job-1" })))
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v7").await;
    let job = client
        .call(
            "Job_Add",
            &params(&[("organizationId", json!("org-1"))]),
            Some(&json!({ "name": "nightly" })),
        )
        .await
        .unwrap();
    assert_eq!(job["id"], json!("job-1"));
}

#[tokio::test]
async fn param_not_in_version() {
    let server = MockServer::start().await;
    mount_token(&server, "v7", "t1").await;

    // Job_Get only takes filters from v8: the client must refuse before calling the server.
    let client = client(&server, "v7").await;
    let err = client
        .call(
            "Job_Get",
            &params(&[("organizationId", json!("org-1"))]),
            None,
        )
        .await
        .unwrap_err();
    assert!(matches!(err, Error::NotInVersion { .. }), "got {err:?}");
}

#[tokio::test]
async fn unknown_op_and_param() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;
    let client = client(&server, "v8").await;

    let err = client.call("Nope", &Map::new(), None).await.unwrap_err();
    assert!(matches!(err, Error::UnknownOperation(_)), "got {err:?}");

    let err = client
        .call("Job_Get", &params(&[("bogus", json!(1))]), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::UnknownParam { .. }), "got {err:?}");
}

#[tokio::test]
async fn missing_path_and_body() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;
    let client = client(&server, "v8").await;

    let err = client
        .call("Job_GetById", &Map::new(), None)
        .await
        .unwrap_err();
    assert!(matches!(err, Error::MissingArgument { .. }), "got {err:?}");

    let err = client.call("Job_Add", &Map::new(), None).await.unwrap_err();
    assert!(matches!(err, Error::MissingArgument { .. }), "got {err:?}");
}

#[tokio::test]
async fn body_follows_the_versions_that_take_it() {
    // CopyJob_Start takes start options in v6 only.
    let server = MockServer::start().await;
    mount_token(&server, "v6", "t1").await;
    Mock::given(method("POST"))
        .and(path("/v6/CopyJobs/c1/start"))
        .and(body_string_contains("\"full\":false"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "s1" })))
        .expect(1)
        .mount(&server)
        .await;
    let v6c = client(&server, "v6").await;
    let session = v6c
        .call(
            "CopyJob_Start",
            &params(&[("id", json!("c1"))]),
            Some(&json!({ "full": false })),
        )
        .await
        .unwrap();
    assert_eq!(session["id"], json!("s1"));

    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;
    let v8c = client(&server, "v8").await;
    let err = v8c
        .call(
            "CopyJob_Start",
            &params(&[("id", json!("c1"))]),
            Some(&json!({ "full": false })),
        )
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Config(_)), "got {err:?}");

    // Job_RemoveSelectedItems gained its body in v8.
    let server = MockServer::start().await;
    mount_token(&server, "v7", "t1").await;
    let v7c = client(&server, "v7").await;
    let err = v7c
        .call(
            "Job_RemoveSelectedItems",
            &params(&[("jobId", json!("j1"))]),
            Some(&json!([])),
        )
        .await
        .unwrap_err();
    assert!(matches!(err, Error::NotInVersion { .. }), "got {err:?}");
}

#[tokio::test]
async fn api_error_parsed() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;

    Mock::given(method("GET"))
        .and(path("/v8/Jobs/missing"))
        .respond_with(ResponseTemplate::new(404).set_body_json(json!({
            "message": "Job not found.",
            "errorCode": "ItemNotFound",
            "stackTrace": null
        })))
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let err = client
        .call("Job_GetById", &params(&[("jobId", json!("missing"))]), None)
        .await
        .unwrap_err();
    match err {
        Error::Api {
            status,
            code,
            message,
            ..
        } => {
            assert_eq!(status, 404);
            assert_eq!(code, "ItemNotFound");
            assert_eq!(message, "Job not found.");
        }
        other => panic!("expected Error::Api, got {other:?}"),
    }
}

#[tokio::test]
async fn call_all_paginates_by_offset() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;

    for (offset, results) in [
        ("0", json!([{ "id": "p1" }, { "id": "p2" }])),
        ("2", json!([{ "id": "p3" }, { "id": "p4" }])),
        ("4", json!([{ "id": "p5" }])),
    ] {
        Mock::given(method("GET"))
            .and(path("/v8/Jobs"))
            .and(query_param("offset", offset))
            .and(query_param("limit", "2"))
            .respond_with(ResponseTemplate::new(200).set_body_json(json!({
                "offset": offset.parse::<u64>().unwrap(),
                "limit": 2,
                "results": results
            })))
            .expect(1)
            .mount(&server)
            .await;
    }

    let client = client(&server, "v8").await;
    let items = client
        .call_all("Job_Get", &params(&[("limit", json!(2))]))
        .await
        .unwrap();
    let ids: Vec<_> = items.iter().map(|i| i["id"].as_str().unwrap()).collect();
    assert_eq!(ids, ["p1", "p2", "p3", "p4", "p5"]);
}

#[tokio::test]
async fn call_all_carries_set_id() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;

    Mock::given(method("GET"))
        .and(path("/v8/Organizations/org-1/Groups"))
        .and(query_param("offset", "0"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({
            "offset": 0, "limit": 1, "setId": "set-9", "results": [{ "id": "g1" }]
        })))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Organizations/org-1/Groups"))
        .and(query_param("offset", "1"))
        .and(query_param("setId", "set-9"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({
            "offset": 1, "limit": 1, "setId": "set-9", "results": []
        })))
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let items = client
        .call_all(
            "OrganizationGroup_Get",
            &params(&[("organizationId", json!("org-1")), ("limit", json!(1))]),
        )
        .await
        .unwrap();
    assert_eq!(items, vec![json!({ "id": "g1" })]);
}

#[tokio::test]
async fn retry_on_401_refreshes() {
    let server = MockServer::start().await;

    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=password"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t1", "r1")))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=refresh_token"))
        .and(body_string_contains("refresh_token=r1"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t2", "r2")))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t1"))
        .respond_with(ResponseTemplate::new(401).set_body_json(json!({
            "message": "token expired", "errorCode": null
        })))
        .up_to_n_times(1)
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t2"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "j1" })))
        .expect(1)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let job = client
        .call("Job_GetById", &params(&[("jobId", json!("j1"))]), None)
        .await
        .unwrap();
    assert_eq!(job["id"], json!("j1"));
}

#[tokio::test]
async fn second_401_is_session_error() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(401).set_body_json(json!({
            "message": "session revoked", "errorCode": null
        })))
        .expect(2)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    let err = client
        .call("Job_GetById", &params(&[("jobId", json!("j1"))]), None)
        .await
        .unwrap_err();
    assert!(
        matches!(&err, Error::Session { message } if message == "session revoked"),
        "got {err:?}"
    );
    assert_eq!(err.status(), Some(401));
}

#[tokio::test]
async fn bad_password_is_auth_error() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .respond_with(ResponseTemplate::new(400).set_body_json(json!({
            "error": "invalid_grant",
            "error_description": "The user name or password is incorrect."
        })))
        .expect(1)
        .mount(&server)
        .await;

    let err = Client::connect(cfg(&server.uri(), Some("v8")))
        .await
        .unwrap_err();
    assert!(
        matches!(err, Error::Auth { status: 400, .. }),
        "got {err:?}"
    );
}

#[tokio::test]
async fn server_error_at_login_is_not_auth_error() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .respond_with(ResponseTemplate::new(503).set_body_json(json!({
            "message": "Service is starting", "errorCode": null
        })))
        .expect(1)
        .mount(&server)
        .await;

    let err = Client::connect(cfg(&server.uri(), Some("v8")))
        .await
        .unwrap_err();
    assert!(matches!(err, Error::Api { status: 503, .. }), "got {err:?}");
}

#[tokio::test]
async fn logout_posts_on_v8() {
    let server = MockServer::start().await;
    mount_token(&server, "v8", "t1").await;
    Mock::given(method("POST"))
        .and(path("/v8/token/logout"))
        .and(header("authorization", "Bearer t1"))
        .respond_with(ResponseTemplate::new(204))
        .expect(1)
        .mount(&server)
        .await;

    client(&server, "v8").await.logout().await.unwrap();
}

#[tokio::test]
async fn logout_on_v6_only_drops_the_token() {
    let server = MockServer::start().await;
    mount_token(&server, "v6", "t1").await;

    // No logout endpoint exists in v6; an unexpected request would 404 and fail the call.
    client(&server, "v6").await.logout().await.unwrap();
    assert_eq!(server.received_requests().await.unwrap().len(), 1);
}

/// After a restart VB365 forgets refresh tokens and answers them with a 500.
#[tokio::test]
async fn refused_refresh_falls_back_to_the_password() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=password"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t1", "r1")))
        .up_to_n_times(1)
        .mount(&server)
        .await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=refresh_token"))
        .respond_with(ResponseTemplate::new(500).set_body_json(json!({
            "message": "Refresh token is not valid", "errorCode": null
        })))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .and(body_string_contains("grant_type=password"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t2", "r2")))
        .expect(1)
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t1"))
        .respond_with(ResponseTemplate::new(401))
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .and(header("authorization", "Bearer t2"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({ "id": "j1" })))
        .expect(2)
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    for _ in 0..2 {
        let job = client
            .call("Job_GetById", &params(&[("jobId", json!("j1"))]), None)
            .await
            .unwrap();
        assert_eq!(job["id"], json!("j1"));
    }
}

/// A failed login must not be retried by every queued call: VB365 admits one
/// `/token` call per second and answers the rest with 429.
#[tokio::test]
async fn failed_login_pauses_further_token_posts() {
    let server = MockServer::start().await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .respond_with(ResponseTemplate::new(200).set_body_json(token_body("t1", "r1")))
        .up_to_n_times(1)
        .mount(&server)
        .await;
    Mock::given(method("POST"))
        .and(path("/v8/token"))
        .respond_with(ResponseTemplate::new(503))
        .expect(2)
        .mount(&server)
        .await;
    Mock::given(method("GET"))
        .and(path("/v8/Jobs/j1"))
        .respond_with(ResponseTemplate::new(401))
        .mount(&server)
        .await;

    let client = client(&server, "v8").await;
    for _ in 0..5 {
        let err = client
            .call("Job_GetById", &params(&[("jobId", json!("j1"))]), None)
            .await
            .unwrap_err();
        assert!(!matches!(err, veeam_365_core::Error::Auth { .. }), "{err}");
    }
}
