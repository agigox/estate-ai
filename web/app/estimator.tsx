"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { errorCode, errorMessage, formatEuros, isPredictionResponse, type PredictionRequest, type PredictionResponse } from "../lib/prediction";

type Commune = { code: string; name: string };
type Result = { prediction: PredictionResponse; description: string };

export default function Estimator({ communes }: { communes: Commune[] }) {
  const [pending, setPending] = useState(false);
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState<string | null>(null);
  const formRef = useRef<HTMLFormElement>(null);
  const resultRef = useRef<HTMLElement>(null);
  const requestRef = useRef<AbortController | null>(null);

  // Cancel an outstanding request when this screen is unmounted.
  useEffect(() => () => requestRef.current?.abort(), []);
  useEffect(() => { if (result) resultRef.current?.focus(); }, [result]);

  function clearOutcome() {
    // A result must never stay visible next to edited property details.
    setResult(null);
    setError(null);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const form = event.currentTarget;
    if (!form.reportValidity()) return;
    const values = new FormData(form);
    if (values.get("area_confirmed") !== "on" || values.get("scope_confirmed") !== "on") return;
    const payload: PredictionRequest = {
      commune_code: String(values.get("commune")),
      property_type: values.get("property_type") === "house" ? "house" : "apartment",
      built_area_m2: Number(values.get("area")),
      main_rooms: Number(values.get("rooms")),
      area_basis: "dvf_built",
      transaction_scope: "single_dwelling_full_ownership",
    };
    const commune = communes.find((item) => item.code === payload.commune_code);
    const description = `${commune?.name} · ${payload.property_type === "house" ? "Maison" : "Appartement"} · ${payload.built_area_m2} m² · ${payload.main_rooms} pièce${payload.main_rooms > 1 ? "s" : ""}`;
    clearOutcome();
    setPending(true);
    const controller = new AbortController();
    requestRef.current = controller;
    // The proxy has its own timeout; this also bounds a stalled browser connection.
    const timer = setTimeout(() => controller.abort(), 15_000);
    try {
      const response = await fetch("/api/predict", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload), signal: controller.signal,
      });
      const body: unknown = await response.json();
      if (!response.ok) setError(errorCode(body));
      else if (!isPredictionResponse(body)) setError("service_unavailable");
      else setResult({ prediction: body, description });
    } catch {
      setError("service_unavailable");
    } finally {
      clearTimeout(timer);
      requestRef.current = null;
      setPending(false);
    }
  }

  const message = error ? errorMessage(error) : null;
  return <>
    <form ref={formRef} className="panel" onSubmit={submit} onChange={clearOutcome} aria-labelledby="form-title" aria-busy={pending}>
      <h2 id="form-title">Votre bien</h2>
      <fieldset disabled={pending}>
        <legend className="sr-only">Caractéristiques et confirmations obligatoires</legend>
        <div className="field-grid">
          <div className="field">
            <label htmlFor="commune">Commune</label>
            <p id="commune-help" className="field-hint">Yvelines (78)</p>
            <select id="commune" name="commune" required defaultValue="" aria-describedby="commune-help">
              <option value="" disabled>Choisir une commune</option>
              {communes.map((commune) => <option key={commune.code} value={commune.code}>{commune.name}</option>)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="property-type">Type de bien</label>
            <p id="type-help" className="field-hint">Appartement ou maison</p>
            <select id="property-type" name="property_type" defaultValue="apartment" aria-describedby="type-help">
              <option value="apartment">Appartement</option><option value="house">Maison</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="area">Surface bâtie (m²)</label>
            <p id="area-hint" className="field-hint">Selon la définition DVF</p>
            <input id="area" name="area" type="number" min="0.01" step="any" required inputMode="decimal" placeholder="Ex. : 72" aria-describedby="area-hint area-help" />
          </div>
          <div className="field">
            <label htmlFor="rooms">Pièces principales</label>
            <p id="rooms-help" className="field-hint">Pas uniquement les chambres</p>
            <input id="rooms" name="rooms" type="number" min="1" step="1" required inputMode="numeric" placeholder="Ex. : 3" aria-describedby="rooms-help" />
          </div>
        </div>
        <div className="confirmations">
          <p id="area-help" className="small muted">La surface bâtie DVF ne correspond pas automatiquement à la surface habitable ou Carrez.</p>
          <details className="area-details">
            <summary>Quelle surface utiliser ?</summary>
            <p>Utilisez une surface vérifiée compatible avec le champ « surface réelle bâtie » de DVF. Ne recopiez pas une surface Carrez ou habitable sans vérifier sa correspondance. Ce prototype ne convertit pas ces surfaces. Si vous ne pouvez pas confirmer, ne lancez pas la simulation.</p>
          </details>
          <label className="checkbox-field"><input type="checkbox" name="area_confirmed" required />
            <span>Je confirme une surface compatible avec la définition DVF.</span>
          </label>
          <label className="checkbox-field"><input type="checkbox" name="scope_confirmed" required />
            <span>La vente concerne un seul logement en pleine propriété.</span>
          </label>
          <p className="small muted">Surface non vérifiée ou droits partiels ? Aucune simulation ne peut être fournie.</p>
        </div>
        <button type="submit" className="primary-button">{pending ? "Calcul en cours…" : "Lancer les simulations"}</button>
      </fieldset>
    </form>
    <div role="status" className={pending ? "state-panel" : "sr-only"} aria-live="polite">
      {pending && <><h2>Calcul en cours</h2><p>Nous préparons les deux simulations. Veuillez patienter.</p></>}
    </div>
    {message && <section className="state-panel" role="alert" aria-labelledby="error-title">
      <h2 id="error-title">{message.title}</h2><p>{message.body}</p>
      <button type="button" className="primary-button" onClick={() => {
        if (message.retry) formRef.current?.requestSubmit();
        else { setError(null); formRef.current?.querySelector<HTMLSelectElement>("select")?.focus(); }
      }}>{message.retry ? "Réessayer" : "Modifier les informations"}</button>
    </section>}
    {result && <section ref={resultRef} tabIndex={-1} className="panel results" aria-labelledby="results-title">
      <h2 id="results-title">Deux scénarios, un même bien</h2>
      <p className="small muted">{result.description}</p>
      <dl className="scenario-values">
        {result.prediction.scenarios.map((scenario) => <div key={String(scenario.dependency_recorded)}>
          <dt>{scenario.label}</dt><dd>{formatEuros(scenario.estimated_transaction_price_eur)}</dd>
        </div>)}
      </dl>
      <p className="small">Chaque montant simule le prix total de la transaction.</p>
      {result.prediction.notices.map((notice) => <p className="small muted" key={notice}>{notice}</p>)}
    </section>}
  </>;
}
