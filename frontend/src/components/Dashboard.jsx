import { chartUrl } from "../api.js";

// Dashboard tab: a summary card grid on top, and the three Seaborn-rendered
// charts below.

function Card({ label, value, valueClass }) {
  return (
    <div className="card">
      <div className="card-label">{label}</div>
      <div className={`card-value ${valueClass || ""}`}>{value}</div>
    </div>
  );
}

export default function Dashboard({ metrics, version }) {
  const m = metrics || {};

  return (
    <div className="dashboard">
      <section className="cards">
        <Card label="Total Components Fed" value={m.totalComponentsFed ?? 0} />
        <Card label="Total Faults Detected" value={m.totalFaultsDetected ?? 0} valueClass="orange" />
        <Card
          label="Needs Inspection / Faulty"
          value={`${m.needInspection ?? 0} / ${m.faulty ?? 0}`}
          valueClass="mixed"
        />
        <div className="card">
          <div className="card-label">Result Distribution</div>
          <div className="dist">
            <span className="green">Pass: {m.passPercentage ?? "0.00%"}</span>
            <span className="orange">Inspect: {m.inspectPercentage ?? "0.00%"}</span>
            <span className="red">Fail: {m.failPercentage ?? "0.00%"}</span>
          </div>
        </div>

        <Card label="Nuts Fed" value={m.nutsFed ?? 0} />
        <Card label="Fasteners Fed" value={m.fastenersFed ?? 0} />
        <Card label="Faults in Nuts" value={m.faultsInNuts ?? 0} valueClass="brown" />
        <Card label="Faults in Fasteners" value={m.faultsInFasteners ?? 0} valueClass="brown" />
      </section>

      <section className="charts">
        <div className="chart chart-wide">
          <img src={chartUrl("fault-trend", version)} alt="Fault % over time" />
        </div>
        <div className="chart">
          <img src={chartUrl("result-distribution", version)} alt="Result distribution" />
        </div>
        <div className="chart">
          <img src={chartUrl("faults-by-type", version)} alt="Faulty components by type" />
        </div>
      </section>
    </div>
  );
}
