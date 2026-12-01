'use strict';

const http = require('node:http');
const net = require('node:net');
const fs = require('node:fs');
const path = require('node:path');

const port = Number(process.env.PORT || 3000);
const redisHost = process.env.REDIS_HOST;

let localVisits = 0;

// Prometheus metrics
let requestCount = 0;
let responseTimeSum = 0;
let responseTimeCount = 0;

const trips = [
  {
    id: 1,
    from: 'Улаанбаатар',
    to: 'Дархан',
    seats: 3,
    status: 'OPEN'
  },
  {
    id: 2,
    from: 'Улаанбаатар',
    to: 'Эрдэнэт',
    seats: 2,
    status: 'OPEN'
  },
  {
    id: 3,
    from: 'Дархан',
    to: 'Улаанбаатар',
    seats: 0,
    status: 'CLOSED'
  }
];

// Prometheus metrics үүсгэх
function metrics() {
  return [
    '# HELP http_requests_total Total HTTP requests',
    '# TYPE http_requests_total counter',
    `http_requests_total ${requestCount}`,

    '# HELP http_request_duration_seconds_sum Total response duration',
    '# TYPE http_request_duration_seconds_sum counter',
    `http_request_duration_seconds_sum ${responseTimeSum}`,

    '# HELP http_request_duration_seconds_count Completed HTTP requests',
    '# TYPE http_request_duration_seconds_count counter',
    `http_request_duration_seconds_count ${responseTimeCount}`,

    ''
  ].join('\n');
}

// Redis холболт
function incrementRedis() {
  return new Promise((resolve, reject) => {
    const socket = net.createConnection({
      host: redisHost,
      port: Number(process.env.REDIS_PORT || 6379)
    });

    let buffer = '';
    let settled = false;

    const finish = (error, value) => {
      if (settled) return;

      settled = true;
      socket.destroy();

      error ? reject(error) : resolve(value);
    };

    socket.setTimeout(2000, () =>
      finish(new Error('Redis timeout'))
    );

    socket.on('error', err => finish(err));

    socket.on('connect', () =>
      socket.write(
        '*2\r\n$4\r\nINCR\r\n$15\r\nintercity:views\r\n'
      )
    );

    socket.on('data', chunk => {
      buffer += chunk.toString('utf8');

      const end = buffer.indexOf('\r\n');

      if (end < 0) return;

      const reply = buffer.slice(0, end);

      if (/^:\d+$/.test(reply)) {
        finish(null, Number(reply.slice(1)));
      } else {
        finish(new Error('Invalid Redis response'));
      }
    });

    socket.on('end', () => {
      if (!settled) {
        finish(new Error('Redis disconnected'));
      }
    });
  });
}

// JSON response
function json(res, status, value) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });

  res.end(JSON.stringify(value));
}

// HTTP server
const server = http.createServer(async (req, res) => {
  const pathname = new URL(
    req.url,
    'http://localhost'
  ).pathname;

  // Prometheus metrics endpoint
  if (pathname === '/metrics' && req.method === 'GET') {
    res.writeHead(200, {
      'Content-Type': 'text/plain; version=0.0.4; charset=utf-8',
      'Cache-Control': 'no-store'
    });

    return res.end(metrics());
  }

  // HTTP хүсэлтийн тоо болон хугацааг хэмжих
  if (pathname !== '/health' && pathname !== '/metrics') {
    const start = process.hrtime.bigint();

    requestCount++;

    res.on('finish', () => {
      const duration =
        Number(process.hrtime.bigint() - start) / 1e9;

      responseTimeSum += duration;
      responseTimeCount++;
    });
  }

  console.log(
    `${new Date().toISOString()} ${req.method} ${pathname}`
  );

  if (req.method !== 'GET') {
    return json(res, 405, {
      error: 'Method not allowed'
    });
  }

  // Health check
  if (pathname === '/health') {
    return json(res, 200, {
      status: 'ok',
      service: 'intercity-lab13'
    });
  }

  // Аяллын жагсаалт
  if (pathname === '/api/trips') {
    return json(res, 200, trips);
  }

  // Хандалтын тоо
  if (pathname === '/api/visits') {
    try {
      const visits = redisHost
        ? await incrementRedis()
        : ++localVisits;

      return json(res, 200, {
        visits,
        storage: redisHost ? 'redis' : 'memory'
      });
    } catch (err) {
      console.error('Redis unavailable:', err.message);

      return json(res, 503, {
        error: 'Redis unavailable',
        storage: 'redis'
      });
    }
  }

  // Буруу endpoint
  if (pathname !== '/') {
    return json(res, 404, {
      error: 'Not found'
    });
  }

  // Үндсэн веб хуудас
  try {
    const html = fs.readFileSync(
      path.join(__dirname, 'public', 'index.html')
    );

    res.writeHead(200, {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-store'
    });

    res.end(html);
  } catch (err) {
    json(res, 500, {
      error: 'Page could not be loaded'
    });
  }
});

// Server ажиллуулах
server.listen(port, '0.0.0.0', () => {
  console.log(
    `Intercity Lab 13 listening on 0.0.0.0:${port}`
  );
});

// Graceful shutdown
process.on('SIGTERM', () => {
  server.close(() => process.exit(0));
});