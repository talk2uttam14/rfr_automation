/** Drop query strings and fragments so OAuth codes and session tokens are not stored. */
export function safeUrl(value: string): string {
  if (!value || value === "about:blank") {
    return value || "";
  }
  try {
    const url = new URL(value);
    return `${url.origin}${url.pathname}`;
  } catch {
    return "[invalid-url]";
  }
}

export function redactText(value: string): string {
  return value
    .replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, "[redacted-email]")
    .replace(/\s+/g, " ")
    .trim();
}

export function safeErrorMessage(error: unknown): string {
  const raw = error instanceof Error ? error.message : String(error);
  const withoutUrls = raw.replace(/https?:\/\/\S+/g, (match) => {
    try {
      return safeUrl(match.replace(/[),.;]+$/, ""));
    } catch {
      return "[url]";
    }
  });
  return redactText(withoutUrls).slice(0, 500);
}
