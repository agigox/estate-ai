import type { Metadata } from "next";
import Link from "next/link";
import SiteHeader from "./site-header";
import styles from "./home.module.css";

export const metadata: Metadata = {
  title: "EstateAI — Comprendre un bien immobilier",
  description: "Explorez une simulation de prix dans les Yvelines ou interrogez un dossier immobilier avec ses sources.",
};

export default function Home() {
  return <>
    <a className="skip-link" href="#home-main">Aller au contenu</a>
    <SiteHeader current="home" />
    <main id="home-main" className={styles.main}>
      <section className={styles.hero} aria-labelledby="home-title">
        <p className="eyebrow">EstateAI · Immobilier</p>
        <h1 id="home-title">Un bien à comprendre.<br />Deux outils pour avancer.</h1>
        <p className={styles.lead}>Explorez une simulation de prix ou trouvez une information dans un dossier immobilier. Choisissez l’outil adapté à votre question.</p>
      </section>
      <div className={styles.cards}>
        <section className={styles.card} aria-labelledby="simulator-title">
          <p className="eyebrow">Yvelines · Ventes passées</p>
          <h2 id="simulator-title">Simulateur immobilier</h2>
          <p>Explorez deux scénarios de prix pour un appartement ou une maison dans les Yvelines, à partir de ventes immobilières DVF.</p>
          <p className="muted small">Une indication expérimentale, pas une expertise immobilière.</p>
          <Link className={`primary-button ${styles.action}`} href="/simulateur">Ouvrir le simulateur</Link>
        </section>
        <section className={styles.card} aria-labelledby="documents-title">
          <p className="eyebrow">Documents · Dossiers fictifs</p>
          <h2 id="documents-title">Assistant documentaire</h2>
          <p>Posez vos questions sur un dossier immobilier et consultez les passages utilisés, avec le nom du fichier et la page.</p>
          <p className="muted small">Quatre dossiers fictifs pour découvrir le service.</p>
          <Link className={`primary-button ${styles.action}`} href="/documents">Interroger un document</Link>
        </section>
      </div>
      <aside className={styles.scope} aria-labelledby="sources-title">
        <h2 id="sources-title">Des résultats à lire avec leurs sources</h2>
        <p className="muted">Le simulateur s’appuie sur des ventes passées. L’assistant utilise uniquement le document choisi et signale les informations non trouvées.</p>
      </aside>
      <footer>Prototype expérimental · Les résultats doivent être vérifiés avant toute décision.</footer>
    </main>
  </>;
}
