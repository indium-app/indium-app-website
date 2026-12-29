wit_bindgen::generate!({ world: "task-program", path: "wit", generate_all });

use exports::indium::plugin::engine::*;
use indium::plugin::report;

struct Plugin;

impl Guest for Plugin {
    // hello://world was pasted: say which files are in it.
    async fn add(offer: Offer, _: Vec<(String, Any)>) -> Result<Answer, Error> {
        let url = offer.url.unwrap_or_default();
        let name = url.trim_start_matches("hello://").trim_end_matches('/');
        let file = FileSpec { name: Some(format!("{name}.txt")), path: None, size: None, request: None, ref_: None, labels: vec![] };
        Ok(Answer::Files(Listing { name: None, files: vec![file] }))
    }

    // The user agreed: make the files in the task's folder.
    async fn start(begin: Begin) -> Result<(), Error> {
        let name = &begin.files[0].name;
        std::fs::write(format!("{}/{name}", begin.folder), "Hello").map_err(failed)?;
        let file = report::File { path: name.clone(), size: Some(5), received: None, ready: None, film: None, origin: None };
        report::files(&begin.task, &[file]);
        report::state(&begin.task, &report::TaskStatus::Completed);
        Ok(())
    }

    // Every function has to be there; what is not needed does nothing.
    async fn update(_: String, _: Change, _: Vec<TaskFile>) -> Result<(), Error> { Ok(()) }
    async fn child(_: String, _: ChildNews, _: Subtask) -> Result<(), Error> { Ok(()) }
    async fn page(_: Option<String>, _: WebPage, _: PageDetail) -> Result<(), Error> { Ok(()) }
    async fn priority(_: String, _: Vec<WantedFile>) -> Result<(), Error> { Ok(()) }
    async fn stop(_: String, _: StopReason) {}
    async fn settings(_: Vec<(String, Any)>, _: Vec<String>) {}
}

fn failed(error: std::io::Error) -> Error {
    Error { name: "Error".into(), message: error.to_string() }
}

export!(Plugin);
