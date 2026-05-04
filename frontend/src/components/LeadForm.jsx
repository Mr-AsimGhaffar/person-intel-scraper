import { useState } from "react";
import { generateEmail } from "../api";

export default function LeadForm({ setResult }) {
  const [name, setName] = useState("");
  const [bio, setBio] = useState("");
  const [company, setCompany] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const email = await generateEmail({ name, bio, company });
      setResult(email);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="lead-form">
      <input
        className="lead-input"
        placeholder="Lead Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        required
      />
      <textarea
        className="lead-textarea"
        placeholder="Lead Experience / Bio"
        value={bio}
        onChange={(e) => setBio(e.target.value)}
        rows={4}
        required
      />
      <textarea
        className="lead-textarea"
        placeholder="Lead Company Information"
        value={company}
        onChange={(e) => setCompany(e.target.value)}
        rows={4}
        required
      />
      <button type="submit" className="lead-button" disabled={loading}>
        {loading ? "Generating..." : "Generate Email"}
      </button>
    </form>
  );
}
