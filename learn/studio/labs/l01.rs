use scraper::{Html, Selector};
use std::{
    collections::HashSet,
    io::{self, Read},
};
use url::Url;
fn main() {
    let mut input = String::new();
    io::stdin().lock().read_to_string(&mut input).unwrap();
    let doc = Html::parse_document(&input);
    let base = Url::parse("https://example.org/").unwrap();
    let selector = Selector::parse("a[href]").unwrap();
    let mut seen = HashSet::new();
    for tag in doc.select(&selector) {
        let Ok(u) = base.join(tag.attr("href").unwrap()) else {
            continue;
        };
        let p = u.path();
        if u.origin() == base.origin()
            && u.username().is_empty()
            && u.password().is_none()
            && p.starts_with("/articles/")
            && seen.insert(p.to_owned())
        {
            println!("{p}");
        }
    }
}
