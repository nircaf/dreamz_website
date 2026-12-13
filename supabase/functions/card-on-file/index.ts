// "Pay when it ships": opens a Stripe Checkout in setup mode. Stripe stores the card
// on a Customer; nothing is charged now and no card data ever touches our servers.
// Charge later from the Stripe Dashboard (Customer → saved card → create payment).
// STRIPE_SECRET_KEY is a Supabase secret: `supabase secrets set STRIPE_SECRET_KEY=...`.

const ALLOWED_ORIGINS = new Set([
  "https://dreamz.rest",
  "https://www.dreamz.rest",
  "https://hypnodreamz.com",
  "https://www.hypnodreamz.com",
  "http://localhost:8000",
  "http://127.0.0.1:8000",
  "http://localhost:8123",
]);

// ponytail: in-stock colors only, keep in sync with data-sold="0" swatches in index.html
const COLORS = new Set(["Black"]);

const STRIPE_KEY = Deno.env.get("STRIPE_SECRET_KEY")!;

function corsHeaders(origin: string | null): Record<string, string> {
  return {
    "Access-Control-Allow-Origin": origin && ALLOWED_ORIGINS.has(origin) ? origin : "https://dreamz.rest",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type",
    "Vary": "Origin",
  };
}

function json(body: unknown, status: number, origin: string | null) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders(origin), "Content-Type": "application/json" },
  });
}

async function stripe(path: string, params: Record<string, string>) {
  const res = await fetch(`https://api.stripe.com/v1/${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${STRIPE_KEY}`, "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams(params),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data?.error?.message ?? `Stripe ${res.status}`);
  return data;
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");

  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders(origin) });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405, origin);
  if (!origin || !ALLOWED_ORIGINS.has(origin)) return json({ error: "Forbidden" }, 403, origin);

  let color = "Black";
  try {
    const body = await req.json();
    if (typeof body?.color === "string") color = body.color;
  } catch { /* default color */ }
  if (!COLORS.has(color)) return json({ error: "That color is sold out." }, 400, origin);

  try {
    // Customer first, so Checkout attaches the saved card to it automatically.
    const customer = await stripe("customers", {
      description: "Dreamz pre-order: pay when it ships",
      "metadata[plan]": "card_on_file",
      "metadata[color]": color,
    });
    const session = await stripe("checkout/sessions", {
      mode: "setup",
      currency: "usd",
      customer: customer.id,
      "payment_method_types[0]": "card",
      success_url: `${origin}/preorder-confirmation.html?plan=card_on_file&session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${origin}/#buy`,
      "metadata[plan]": "card_on_file",
      "metadata[color]": color,
      "custom_text[submit][message]":
        "You won't be charged today. Your card is stored by Stripe and charged $199.90 only when your Dreamz mask ships.",
    });
    return json({ url: session.url }, 200, origin);
  } catch (err) {
    console.error("card-on-file session failed", err);
    return json({ error: "Couldn't open secure checkout. Please try again." }, 502, origin);
  }
});
