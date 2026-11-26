import type { Metadata } from "next";
import Link from "next/link";
import Assistant from "./assistant";
import SiteHeader from "../site-header";
import styles from "./documents.module.css";

export const metadata: Metadata = { title: "EstateAI — Assistant documentaire" };

export default function DocumentsPage() {
  return <div className={styles.page}>
    <a className="skip-link" href="#documents-main">Aller à l’assistant</a>
    <SiteHeader current="documents" />
    <main id="documents-main" className={styles.main}>
      <div className={styles.introduction}>
        <p className="eyebrow">Documents immobiliers</p>
        <h1>Interrogez le dossier d’un bien</h1>
        <p className="muted">Posez une question et retrouvez les passages utilisés pour vous répondre.</p>
      </div>
      <aside className={styles.notice} aria-label="Données fictives">
        <strong>Démo · 4 dossiers fictifs</strong>
        <p>Les biens et les montants sont inventés pour cette démonstration.</p>
      </aside>
      <Assistant />
      <Link className={styles.back} href="/simulateur">Revenir au simulateur immobilier</Link>
    </main>
  </div>;
}
