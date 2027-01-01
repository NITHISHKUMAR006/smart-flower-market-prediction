import { formatDate, formatRupees } from "../utils/formatters.js";

export default function ForecastTable({ points = [] }) {
  if (!points.length) {
    return (
      <p className="muted">
        No prediction yet. Connect verified historical data and generate a forecast.
      </p>
    );
  }

  return (
    <div className="table-wrap">
      <table className="table">
        <caption className="sr-only">Predicted flower market prices</caption>
        <thead>
          <tr>
            <th scope="col">Date</th>
            <th scope="col">Predicted modal price</th>
            <th scope="col">Type</th>
          </tr>
        </thead>
        <tbody>
          {points.map((point) => (
            <tr key={point.date}>
              <td>{formatDate(point.date)}</td>
              <td>
                <b>{formatRupees(point.predicted_modal_price)}</b>
              </td>
              <td>
                <span className="tag">MODEL ESTIMATE</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
