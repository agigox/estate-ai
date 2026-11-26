import type { Metadata } from "next";
import catalog from "../../data/communes.json";
import Estimator from "../estimator";
import SiteHeader from "../site-header";

export const metadata: Metadata = { title: "EstateAI — Simulateur immobilier dans les Yvelines" };

export default function SimulatorPage() {
  return <>
    <a className="skip-link" href="#main">Aller au simulateur</a>
    <SiteHeader current="simulateur" />
    <main id="main">
      <div className="introduction">
        <p className="eyebrow">Simulation expérimentale</p>
        <h1>Simuler le prix d’un bien</h1>
        <p className="muted">Appartements et maisons dans les Yvelines, à partir de ventes immobilières DVF.</p>
      </div>
      <Estimator communes={catalog.communes} />
      <aside className="warning" aria-labelledby="warning-title">
        <h2 id="warning-title">Une indication, pas une expertise</h2>
        <p>Simulation fondée sur des ventes passées. Le résultat peut être erroné et ne garantit pas le prix de vente actuel.</p>
      </aside>
      <footer>
        <p><a href="/documents">Consulter l’assistant documentaire</a></p>
        <p>Source : <a href="https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees">DGFiP / DVF</a> · ventes 2022–2023</p>
        <p>Données récupérées le 06/10/2026 · Licence Ouverte 2.0</p>
      </footer>
    </main>
  </>;
}
