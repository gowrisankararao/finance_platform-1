const express = require('express');

const app = express();
const port = 3000;
const pythonApi = 'http://127.0.0.1:8000';

app.get('/health', (_request, response) => {
  response.json({ status: 'ok', service: 'finance-api-gateway' });
});

app.use('/api', async (request, response) => {
  try {
    if (request.method !== 'GET') {
      return response.status(405).json({ detail: 'Only GET requests are enabled for now.' });
    }

    // originalUrl keeps /api/v1/... when Express handles the /api mount.
    const upstreamUrl = new URL(request.originalUrl, pythonApi);
    const upstream = await fetch(upstreamUrl);
    const body = await upstream.text();

    response.status(upstream.status);
    const contentType = upstream.headers.get('content-type');
    if (contentType) response.setHeader('content-type', contentType);

    response.send(body);
  } catch (error) {
    console.error('Python API request failed:', error.message);
    response.status(502).json({ detail: 'Finance API is unavailable.' });
  }
});

app.listen(port, '127.0.0.1', () => {
  console.log(`Finance gateway running at http://127.0.0.1:${port}`);
});