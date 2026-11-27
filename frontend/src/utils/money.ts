import type { MoneyValue } from "../contracts/api";

function toMinorUnits(value: MoneyValue): bigint {
  const text = String(value).trim();
  const negative = text.startsWith("-");
  const unsigned = negative ? text.slice(1) : text;
  const [whole = "0", fraction = ""] = unsigned.split(".");
  const cents = `${fraction}00`.slice(0, 2);
  const minor = BigInt(whole || "0") * 100n + BigInt(cents || "0");
  return negative ? -minor : minor;
}

export function sumMoney(values: Array<MoneyValue | null>): string | null {
  const available = values.filter((value): value is MoneyValue => value !== null);
  if (available.length === 0) return null;
  const minor = available.reduce((total, value) => total + toMinorUnits(value), 0n);
  const negative = minor < 0n;
  const absolute = negative ? -minor : minor;
  const whole = absolute / 100n;
  const cents = String(absolute % 100n).padStart(2, "0");
  return `${negative ? "-" : ""}${whole}.${cents}`;
}
