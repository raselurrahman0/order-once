import { useEffect, useRef, useState } from "react";

// The saved record survives refresh and is shared between tabs.
const STORE = "order-once";
const read = () => {
  try { return JSON.parse(localStorage.getItem(STORE)); } catch { return null; }
};
const slow = new URLSearchParams(location.search).has("slow");

export default function App() {
  const [record, setRecord] = useState(read); // {key, size, order?}
  const [size, setSize] = useState(read()?.size ?? 41);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const lock = useRef(false); // changes instantly, unlike state

  const save = (v) => {
    if (v) localStorage.setItem(STORE, JSON.stringify(v));
    else localStorage.removeItem(STORE);
    setRecord(v);
  };

  async function placeOrder() {
    if (lock.current) return;
    lock.current = true;
    setSending(true);
    setError("");

    try {
      // Reuse the existing key. A new key is made only when there is no order yet.
      const current = read() ?? { key: crypto.randomUUID(), size };
      save(current); // saved BEFORE sending, so a refresh cannot lose it
      if (current.order) return;

      const res = await fetch("/api/orders", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Idempotency-Key": current.key,
          ...(slow && { "X-Test-Slow": "1" }),
        },
        body: JSON.stringify({ size: current.size }),
        signal: AbortSignal.timeout(10000),
      });
      if (res.status === 400 || res.status === 409) {
        save(null);
        setError("The order was not accepted. Please try again.");
        return;
      }
      if (!res.ok) throw new Error();
      const data = await res.json();
      save({ ...current, order: data.order });
    } catch {
      // Unknown result: keep the same key so a retry is safe.
      setError("We could not confirm your order. Retrying will not create a second one.");
    } finally {
      lock.current = false;
      setSending(false);
    }
  }

  async function resetOrder() {
    if (lock.current || !window.confirm("Delete this order and start again?")) return;
    lock.current = true;
    setError("");
    try {
      const res = await fetch("/api/orders", {
        method: "DELETE",
        headers: { "Idempotency-Key": record.key },
      });
      if (!res.ok) throw new Error();
      save(null);
    } catch {
      setError("Reset failed. Please try again.");
    } finally {
      lock.current = false;
    }
  }

  useEffect(() => {
    const pending = read();
    if (pending && !pending.order) placeOrder(); // finish after a refresh
    const sync = () => setRecord(read()); // another tab changed it
    window.addEventListener("storage", sync);
    return () => window.removeEventListener("storage", sync);
  }, []);

  const done = record?.order;

  return (
    <main>
      <div className="shoe" aria-hidden="true">👟</div>
      <h1>Canvas Runner</h1>
      <p>৳2,450 for one pair</p>

      {done ? (
        <section role="status">
          <h2>Order #{done.id} confirmed</h2>
          <p>1 pair, size {done.size}, ৳{done.price}</p>
          <button className="secondary" onClick={() => { save(null); setError(""); }}>
            Order another pair
          </button>
          <button className="reset" onClick={resetOrder}>Reset (delete this order)</button>
          {error && <p className="error" role="alert">{error}</p>}
        </section>
      ) : (
        <>
          <fieldset disabled={sending || !!record}>
            <legend>Size</legend>
            {[39, 40, 41, 42, 43].map((s) => (
              <label key={s}>
                <input type="radio" name="size" checked={(record?.size ?? size) === s}
                       onChange={() => setSize(s)} />
                <span>{s}</span>
              </label>
            ))}
          </fieldset>
          <button onClick={placeOrder} disabled={sending}>
            {sending ? "Placing order…" : record ? "Retry order" : "Place order"}
          </button>
          {error && <p className="error" role="alert">{error}</p>}
        </>
      )}
    </main>
  );
}
