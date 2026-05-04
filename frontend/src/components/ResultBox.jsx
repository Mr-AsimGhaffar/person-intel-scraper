export default function ResultBox({ result }) {
  return (
    <div className="result-box">
      {result || "Generated email will appear here..."}
    </div>
  );
}
