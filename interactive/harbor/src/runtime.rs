use crate::{
    Store,
    domain::{Error, Result},
};
use std::{sync::Arc, time::Duration};
use tokio::{
    sync::{Semaphore, oneshot},
    task::spawn_blocking,
    time::{MissedTickBehavior, interval},
};

#[derive(Clone)]
pub struct Service {
    store: Store,
    slots: Arc<Semaphore>,
}
impl Service {
    pub fn new(store: Store) -> Self {
        Self {
            store,
            slots: Arc::new(Semaphore::new(8)),
        }
    }
    /// 許可證跟著阻塞任務走，HTTP 客戶端斷線也不會提早歸還。
    pub async fn run<T, F>(&self, f: F) -> Result<T>
    where
        T: Send + 'static,
        F: FnOnce(Store) -> Result<T> + Send + 'static,
    {
        let permit = self
            .slots
            .clone()
            .try_acquire_owned()
            .map_err(|_| Error::Busy)?;
        let store = self.store.clone();
        spawn_blocking(move || {
            let _guard = permit;
            f(store)
        })
        .await
        .map_err(|_| Error::Internal)?
    }
    pub async fn worker(self, mut stop: oneshot::Receiver<()>) {
        let mut timer = sweep_timer();
        loop {
            tokio::select! {
                biased;
                _=&mut stop => break,
                _=timer.tick()=>match self.run(|s|s.sweep()).await{
                    Ok(0)=>{},
                    Ok(n)=>eprintln!("expired={n}"),
                    Err(err)=>eprintln!("sweep failed: {err:?}")
                }
            }
        }
    }
}

fn sweep_timer() -> tokio::time::Interval {
    let mut timer = interval(Duration::from_secs(2));
    timer.set_missed_tick_behavior(MissedTickBehavior::Skip);
    timer
}

#[cfg(test)]
#[tokio::test(start_paused = true)]
async fn skip_after_slow_sweep() {
    use tokio::time::{Duration, Instant, advance};
    let start = Instant::now();
    let mut ticks = sweep_timer();
    assert_eq!(ticks.tick().await, start);
    advance(Duration::from_secs(5)).await;
    assert_eq!(ticks.tick().await, start + Duration::from_secs(2));
    assert_eq!(Instant::now(), start + Duration::from_secs(5));
    assert_eq!(ticks.tick().await, start + Duration::from_secs(6));
}
