use crate::{domain::*, runtime::Service};
use axum::{
    Json, Router,
    extract::{DefaultBodyLimit, Path, State},
    http::StatusCode as Code,
    response::{IntoResponse, Response},
    routing::{get, post, put},
};
use rusqlite::{Error as Sql, ErrorCode};
use serde_json::json;

impl IntoResponse for Error {
    fn into_response(self) -> Response {
        let code = match &self {
            Error::Missing => Code::NOT_FOUND,
            Error::Invalid => Code::UNPROCESSABLE_ENTITY,
            Error::Conflict | Error::Reused | Error::Shortage | Error::Capacity => Code::CONFLICT,
            Error::Busy => Code::SERVICE_UNAVAILABLE,
            Error::Storage(Sql::SqliteFailure(e, _))
                if matches!(e.code, ErrorCode::DatabaseBusy | ErrorCode::DatabaseLocked) =>
            {
                Code::SERVICE_UNAVAILABLE
            }
            _ => Code::INTERNAL_SERVER_ERROR,
        };
        let message = if code.is_server_error() {
            eprintln!("request failed: {self:?}");
            if code == Code::SERVICE_UNAVAILABLE {
                "busy".to_owned()
            } else {
                "internal failure".to_owned()
            }
        } else {
            self.to_string()
        };
        (code, Json(json!({"error":message}))).into_response()
    }
}
pub fn router(service: Service) -> Router {
    Router::new()
        .route("/health", get(|| async { "ok" }))
        .route("/receipts/{id}", put(receive))
        .route("/stock/{sku}", get(stock))
        .route("/orders", post(hold))
        .route("/orders/{id}", get(order))
        .route("/orders/{id}/{action}", post(change))
        .route("/events/{after}", get(events))
        .layer(DefaultBodyLimit::max(16384))
        .with_state(service)
}
async fn receive(
    State(app): State<Service>,
    Path(id): Path<String>,
    Json(line): Json<Line>,
) -> Result<Json<Inventory>> {
    app.run(move |db| db.receive(&id, &line)).await.map(Json)
}
async fn stock(State(app): State<Service>, Path(sku): Path<String>) -> Result<Json<Inventory>> {
    app.run(move |db| db.stock(&sku)).await.map(Json)
}
async fn hold(State(app): State<Service>, Json(req): Json<Hold>) -> Result<Json<Order>> {
    app.run(move |db| db.hold(req)).await.map(Json)
}
async fn order(State(app): State<Service>, Path(id): Path<String>) -> Result<Json<Order>> {
    app.run(move |db| db.order(&id)).await.map(Json)
}
async fn change(
    State(app): State<Service>,
    Path((id, action)): Path<(String, Action)>,
) -> Result<Json<Order>> {
    app.run(move |db| db.change(&id, action)).await.map(Json)
}
async fn events(State(app): State<Service>, Path(after): Path<i64>) -> Result<Json<Vec<Movement>>> {
    app.run(move |db| db.events(after)).await.map(Json)
}
