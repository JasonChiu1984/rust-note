use axum::{
    Router,
    body::{Body, to_bytes},
    http::Request,
};
use harbor::{Store, api::router, runtime::Service};
use tower::ServiceExt;
fn app() -> (tempfile::TempDir, Router) {
    let dir = tempfile::tempdir().unwrap();
    let s = Store::with_clock(dir.path().join("http.db"), || 100).unwrap();
    (dir, router(Service::new(s)))
}
async fn call(app: &Router, method: &str, path: &str, input: &str, status: u16) -> String {
    let req = Request::builder()
        .uri(path)
        .method(method)
        .header("content-type", "application/json")
        .body(Body::from(input.to_owned()))
        .unwrap();
    let res = app.clone().oneshot(req).await.unwrap();
    assert_eq!(res.status().as_u16(), status, "{method} {path}");
    String::from_utf8(to_bytes(res.into_body(), 65536).await.unwrap().to_vec()).unwrap()
}
#[tokio::test]
async fn round_trip() {
    let (_d, a) = app();
    call(&a, "PUT", "/receipts/r", r#"{"sku":"A","qty":3}"#, 200).await;
    let req = r#"{"id":"o","ttl":90,"lines":[{"sku":"A","qty":2}]}"#;
    call(&a, "POST", "/orders", req, 200).await;
    call(&a, "POST", "/orders/o/confirm", "", 200).await;
    call(&a, "POST", "/orders/o/cancel", "", 409).await;
    let body = call(&a, "GET", "/orders/o", "", 200).await;
    assert!(body.contains("confirmed"));
    let stock = call(&a, "GET", "/stock/A", "", 200).await;
    let json: serde_json::Value = serde_json::from_str(&stock).unwrap();
    assert_eq!(json["sold"], 2);
    let events = call(&a, "GET", "/events/2", "", 200).await;
    let rows: Vec<serde_json::Value> = serde_json::from_str(&events).unwrap();
    assert_eq!(rows.len(), 1);
    assert_eq!(rows[0]["seq"], 3);
    assert_eq!(rows[0]["kind"], "confirmed");
    let tail = call(&a, "GET", "/events/3", "", 200).await;
    let rows: Vec<serde_json::Value> = serde_json::from_str(&tail).unwrap();
    assert!(rows.is_empty());
}
#[tokio::test]
async fn bad_inputs() {
    let (_d, a) = app();
    call(&a, "GET", "/stock/Z", "", 404).await;
    call(&a, "POST", "/orders", "{", 400).await;
    call(&a, "POST", "/orders", &"x".repeat(17000), 413).await;
    call(&a, "PUT", "/receipts/r", r#"{"sku":"A","qty":0}"#, 422).await;
    call(
        &a,
        "PUT",
        "/receipts/r",
        r#"{"sku":"A","qty":1,"extra":true}"#,
        422,
    )
    .await;
    call(&a, "POST", "/orders/o/unknown", "", 400).await;
    call(&a, "GET", "/events/-1", "", 422).await;
}
#[tokio::test]
async fn saturated_then_recovered() {
    let dir = tempfile::tempdir().unwrap();
    let db = Store::open(dir.path().join("load.db")).unwrap();
    let service = Service::new(db);
    let app = router(service.clone());
    let (ready, mut seen) = tokio::sync::mpsc::channel(8);
    let mut workers = Vec::new();
    for _ in 0..8 {
        let (release, wait) = std::sync::mpsc::channel::<()>();
        let s = service.clone();
        let r = ready.clone();
        let task = tokio::spawn(async move {
            s.run(move |_| {
                r.blocking_send(()).unwrap();
                wait.recv_timeout(std::time::Duration::from_secs(10))
                    .unwrap();
                Ok(())
            })
            .await
        });
        workers.push((release, task));
    }
    drop(ready);
    for _ in 0..8 {
        seen.recv().await.unwrap();
    }
    let busy = call(&app, "GET", "/events/0", "", 503).await;
    assert_eq!(
        serde_json::from_str::<serde_json::Value>(&busy).unwrap()["error"],
        "busy"
    );
    // 取消等待 JoinHandle 的非同步任務，已開始的阻塞工作仍保有名額。
    let (release, cancelled) = workers.pop().unwrap();
    cancelled.abort();
    assert!(cancelled.await.unwrap_err().is_cancelled());
    call(&app, "GET", "/events/0", "", 503).await;
    release.send(()).unwrap();
    // 另外七名工作者仍在阻塞，必須等第八張許可歸還才能成功。
    tokio::time::timeout(std::time::Duration::from_secs(3), async {
        loop {
            let res = app
                .clone()
                .oneshot(Request::get("/events/0").body(Body::empty()).unwrap())
                .await
                .unwrap();
            match res.status().as_u16() {
                200 => break,
                503 => tokio::time::sleep(std::time::Duration::from_millis(5)).await,
                other => panic!("unexpected {other}"),
            }
        }
    })
    .await
    .unwrap();
    for (release, task) in workers {
        release.send(()).unwrap();
        task.await.unwrap().unwrap();
    }
    assert_eq!(call(&app, "GET", "/events/0", "", 200).await, "[]");
}
#[tokio::test]
async fn protocol_errors() {
    let (_d, a) = app();
    call(&a, "GET", "/events/nope", "", 400).await;
    call(&a, "GET", "/nope", "", 404).await;
    call(&a, "GET", "/orders", "", 405).await;
    let req = Request::post("/orders").body(Body::from("{}")).unwrap();
    assert_eq!(a.oneshot(req).await.unwrap().status().as_u16(), 415);
}
#[tokio::test]
async fn stop_wins_over_initial_worker_tick() {
    use harbor::domain::{Hold, Line, Status};
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("stop.db");
    let db = Store::with_clock(&path, || 100).unwrap();
    let line = Line {
        sku: "A".into(),
        qty: 1,
    };
    db.receive("r", &line).unwrap();
    db.hold(Hold {
        id: "o".into(),
        ttl: 1,
        lines: vec![line],
    })
    .unwrap();
    let late = Store::with_clock(path, || 101).unwrap();
    let (tx, rx) = tokio::sync::oneshot::channel();
    tx.send(()).unwrap();
    Service::new(late.clone()).worker(rx).await;
    assert_eq!(late.order("o").unwrap().status, Status::Held);
    assert_eq!(late.sweep().unwrap(), 1);
}

#[tokio::test]
async fn distinguish_two_422_responses() {
    let (_d, app) = app();
    for (payload, media_type) in [
        (r#"{"sku":"A","qty":0}"#, "application/json"),
        (r#"{"sku":"A","qty":1,"extra":true}"#, "text/plain"),
    ] {
        let req = Request::builder()
            .uri("/receipts/r")
            .method("PUT")
            .header("content-type", "application/json")
            .body(Body::from(payload))
            .unwrap();
        let res = app.clone().oneshot(req).await.unwrap();
        assert_eq!(res.status(), 422);
        let kind = res.headers()["content-type"].to_str().unwrap();
        assert_eq!(kind.split(';').next(), Some(media_type));
        let body = to_bytes(res.into_body(), 65536).await.unwrap();
        if media_type == "application/json" {
            let json: serde_json::Value = serde_json::from_slice(&body).unwrap();
            assert_eq!(json["error"], "invalid input");
        } else {
            assert!(std::str::from_utf8(&body).unwrap().contains("extra"));
        }
    }
    call(&app, "GET", "/stock/A", "", 404).await;
}
