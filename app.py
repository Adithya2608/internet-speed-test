from flask import Flask, render_template_string, jsonify
import speedtest, time

app = Flask(__name__)

# HTML template in the same file
HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Internet Speed Test</title>
  <style>
    body { font-family: Arial, sans-serif; max-width:640px; margin:50px auto; text-align:center; }
    button { padding:12px 20px; font-size:16px; }
    .result { margin-top:20px; font-size:18px; }
    .small { color:#666; font-size:13px; }
  </style>
</head>
<body>
  <h1>Internet Speed Test</h1>
  <p class="small">Click "Run Test" — test may take 10–30 seconds depending on your connection.</p>
  <button id="runBtn">Run Test</button>
  <div class="result" id="result"></div>

  <script>
    const runBtn = document.getElementById('runBtn');
    const resultDiv = document.getElementById('result');

    runBtn.addEventListener('click', async () => {
      runBtn.disabled = true;
      runBtn.textContent = 'Testing...';
      resultDiv.innerHTML = 'Running test... please wait.';

      try {
        const resp = await fetch('/api/test');
        const json = await resp.json();
        if (json.status !== 'ok') throw new Error(json.message);

        const d = json.data;
        resultDiv.innerHTML = `
          <strong>Download:</strong> ${d.download_mbps} Mbps<br/>
          <strong>Upload:</strong> ${d.upload_mbps} Mbps<br/>
          <strong>Ping:</strong> ${d.ping_ms} ms<br/>
          <div class="small">Measured at ${new Date(d.timestamp*1000).toLocaleString()}</div>
        `;
      } catch (err) {
        resultDiv.innerHTML = '<span style="color:red">Error: ' + err.message + '</span>';
      } finally {
        runBtn.disabled = false;
        runBtn.textContent = 'Run Test';
      }
    });
  </script>
</body>
</html>
"""

def run_speedtest():
    s = speedtest.Speedtest()
    s.get_best_server()
    dl = s.download()
    ul = s.upload()
    return {
        "download_mbps": round(dl / 1_000_000, 2),
        "upload_mbps": round(ul / 1_000_000, 2),
        "ping_ms": s.results.ping,
        "timestamp": time.time()
    }

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/test")
def api_test():
    try:
        results = run_speedtest()
        return jsonify({"status": "ok", "data": results})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
