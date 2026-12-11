import http from "k6/http";
import { check } from "k6";

const codes = open("/load/codes.txt").split("\n");

export const options = {
  scenarios: {
    redirects: {
      executor: "constant-arrival-rate",
      rate: Number(__ENV.RATE || 100),
      timeUnit: "1s",
      duration: __ENV.DURATION || "30s",
      preAllocatedVUs: 50,
      maxVUs: 500,
    },
  },
  summaryTrendStats: ["avg", "p(50)", "p(95)", "p(99)", "max"],
};

export default function () {
  const code = codes[Math.floor(Math.random() * codes.length)];
  const res = http.get(`${__ENV.BASE}/${code}`, { redirects: 0 });
  check(res, { "is 302": (r) => r.status === 302 });
}
