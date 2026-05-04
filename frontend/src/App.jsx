import { useState } from "react";
import LeadForm from "./components/LeadForm";
import ResultBox from "./components/ResultBox";
import "./App.css";

export default function App() {
  const [result, setResult] = useState("");

  return (
    <div className="app-container">
      <h1 className="app-title">AliSquare Cold Email Generator</h1>
      <div className="form-card">
        <LeadForm setResult={setResult} />
        <ResultBox result={result} />
      </div>
      <footer className="app-footer">Powered by AliSquare IoT Solutions</footer>
    </div>
  );
}
