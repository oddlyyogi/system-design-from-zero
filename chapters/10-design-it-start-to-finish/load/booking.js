import http from "k6/http";
import { check } from "k6";

const BASE = __ENV.BOOKING || "http://booking:8000";
const SEATS = Number(__ENV.SEATS || 100);
const json = { headers: { "Content-Type": "application/json" } };

export const options = {
  scenarios: {
    book: {
      executor: "constant-arrival-rate",
      rate: Number(__ENV.RATE || 200),
      timeUnit: "1s",
      duration: "10s",
      preAllocatedVUs: 50,
      maxVUs: 500,
    },
  },
  summaryTrendStats: ["avg", "p(50)", "p(95)", "p(99)", "max"],
};

export default function () {
  const seat = 1 + Math.floor(Math.random() * SEATS);
  const user = `user-${__VU}-${__ITER}`;
  const body = JSON.stringify({ seat: seat, user: user });
  const res = http.post(`${BASE}/book`, body, json);
  check(res, {
    "booked or taken": (r) => r.status === 201 || r.status === 409,
  });
}
