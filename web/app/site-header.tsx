"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import styles from "./site-header.module.css";

export default function SiteHeader({ current }: { current: "home" | "simulateur" | "documents" }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [open, setOpen] = useState(false);
  const close = () => dialog.current?.close();

  useEffect(() => {
    const desktop = matchMedia("(min-width: 901px)");
    const onResize = () => { if (desktop.matches) dialog.current?.close(); };
    desktop.addEventListener("change", onResize);
    return () => desktop.removeEventListener("change", onResize);
  }, []);

  const navigation = <>
    <Link href="/" className={styles.logo} aria-label="EstateAI — accueil" onClick={close}>
      <img src="/estate-ai-sidebar-logo.svg" alt="EstateAI" width="90.41" height="120.404" />
    </Link>
    <nav aria-label="Navigation principale" className={styles.navigation}>
      <Link href="/" onClick={close} aria-current={current === "home" ? "page" : undefined}>Accueil</Link>
      <Link href="/simulateur" onClick={close} aria-current={current === "simulateur" ? "page" : undefined}>Simulateur</Link>
      <Link href="/documents" onClick={close} aria-current={current === "documents" ? "page" : undefined}>Assistant documentaire</Link>
    </nav>
  </>;

  return <>
    <aside className={`${styles.sidebar} ${styles.desktop}`}>{navigation}</aside>
    <header className={styles.mobile}>
      <Link href="/" aria-label="EstateAI — accueil">EstateAI</Link>
      <button ref={trigger} type="button" aria-expanded={open} aria-controls="mobile-navigation" onClick={() => { dialog.current?.showModal(); setOpen(true); }}>Menu</button>
    </header>
    <dialog ref={dialog} id="mobile-navigation" className={styles.dialog} aria-label="Menu de navigation" onClose={() => { setOpen(false); trigger.current?.focus(); }} onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
      <button className={styles.close} type="button" onClick={close} autoFocus>Fermer</button>
      <div className={styles.sidebar}>{navigation}</div>
    </dialog>
  </>;
}
