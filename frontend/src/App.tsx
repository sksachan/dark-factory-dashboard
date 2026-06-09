import { useState } from "react";
import RunHistory from "./components/RunHistory";
import IdeaForm from "./components/IdeaForm";

type View = "history" | "submit";

export default function App() {
  const [view, setView] = useState<View>("history");

  return (
    <div className="app">
      <header className="tab-bar">
        <button
          className={view === "history" ? "tab active" : "tab"}
          onClick={() => setView("history")}
        >
          History
        </button>
        <button
          className={view === "submit" ? "tab active" : "tab"}
          onClick={() => setView("submit")}
        >
          Submit Idea
        </button>
      </header>
      <main className="view">
        {view === "history" ? <RunHistory /> : <IdeaForm />}
      </main>
    </div>
  );
}
