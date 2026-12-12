import http from "k6/http";
import { check } from "k6";

const codes = open("/load/codes.txt").split("\n");
const json = { headers: { "Content-Type": "application/json" } };

export const options = {
  scenarios: {
    creates: {
      executor: "constant-arrival-rate",
      exec: "create",
      rate: Number(__ENV.CREATES || 8),
      timeUnit: "1s",
      duration: "30s",
      preAllocatedVUs: 50,
      maxVUs: 1000,
    },
    redirects: {
      executor: "constant-arrival-rate",
      exec: "redirect",
      rate: Number(__ENV.RATE || 200),
      timeUnit: "1s",
      duration: "30s",
      preAllocatedVUs: 50,
      maxVUs: 1000,
    },
  },
  thresholds: {
    "http_req_duration{scenario:creates}": ["p(99)<1000"],
    "http_req_duration{scenario:redirects}": ["p(99)<1000"],
    "http_req_failed{scenario:creates}": ["rate<0.01"],
    "http_req_failed{scenario:redirects}": ["rate<0.01"],
  },
  summaryTrendStats: ["avg", "p(50)", "p(95)", "p(99)", "max"],
};

export function create() {
  const body = JSON.stringify({ url: `https://example.com/${__ITER}` });
  const res = http.post(`${__ENV.BASE}/links`, body, json);
  check(res, { "is 201": (r) => r.status === 201 });
}

export function redirect() {
  const code = codes[Math.floor(Math.random() * codes.length)];
  const res = http.get(`${__ENV.BASE}/${code}`, { redirects: 0 });
  check(res, { "is 302": (r) => r.status === 302 });
}
