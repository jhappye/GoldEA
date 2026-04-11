async function fetchJSON(path) {
  const res = await fetch(path);
  if (!res.ok) {
    throw new Error(`Request failed: ${path}`);
  }
  return res.json();
}

async function fetchReport() {
  const res = await fetch('/report');
  if (!res.ok) {
    throw new Error('Report request failed');
  }
  return res.text();
}

async function refresh() {
  try {
    const [predict, signal, report] = await Promise.all([
      fetchJSON('/predict'),
      fetchJSON('/signal'),
      fetchReport(),
    ]);

    document.getElementById('price').textContent = `${predict.price}`;
    document.getElementById('probability').textContent = `${(predict.probability * 100).toFixed(2)}% (${predict.trend})`;
    document.getElementById('signal').textContent = `${signal.signal} | Entry ${signal.entry}`;
    document.getElementById('report').textContent = report;
  } catch (error) {
    document.getElementById('report').textContent = `Error: ${error.message}`;
  }
}

document.getElementById('refreshBtn').addEventListener('click', refresh);
refresh();
