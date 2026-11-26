import { NextRequest, NextResponse } from "next/server";

async function proxy(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  const { path } = await context.params;
  if (path.some(part => part === ".." || part === ".") || !["auth", "doctor", "pharmacy", "patient", "medicines", "notifications", "community"].includes(path[0])) {
    return NextResponse.json({ detail: "Route introuvable." }, { status: 404 });
  }
  const mutating = !["GET", "HEAD"].includes(request.method);
  if (mutating && request.headers.get("origin") !== request.nextUrl.origin) {
    return NextResponse.json({ detail: "Origine non autorisée." }, { status: 403 });
  }
  const headers = new Headers({ Accept: "application/json" });
  headers.set("Cookie", ["mediradar_access", "mediradar_refresh"].map(name => `${name}=${request.cookies.get(name)?.value ?? ""}`).join("; "));
  if (mutating) {
    const contentType = request.headers.get("content-type");
    if (contentType) headers.set("Content-Type", contentType);
    headers.set("Origin", request.nextUrl.origin);
  }
  try {
    const base = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1").replace(/\/$/, "");
    const upstream = await fetch(`${base}/${path.map(encodeURIComponent).join("/")}${request.nextUrl.search}`, {
      method: request.method, headers, body: mutating ? await request.arrayBuffer() : undefined,
      cache: "no-store", redirect: "manual", signal: AbortSignal.timeout(30_000),
    });
    const outgoing = new Headers({ "Cache-Control": "no-store" });
    outgoing.set("Content-Type", upstream.headers.get("content-type") ?? "application/json");
    for (const cookie of upstream.headers.getSetCookie()) outgoing.append("Set-Cookie", cookie);
    return new NextResponse(upstream.status === 204 ? null : await upstream.arrayBuffer(), { status: upstream.status, headers: outgoing });
  } catch { return NextResponse.json({ detail: "Service temporairement indisponible." }, { status: 503 }); }
}
export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const PATCH = proxy;
