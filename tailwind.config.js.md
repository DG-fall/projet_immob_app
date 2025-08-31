// tailwind.config.js
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx,html}"],
  theme: {
    extend: {
      colors: {
        bg: "#F3FBF8",
        surface: "#FFFFFF",
        primary: { DEFAULT: "#0E7A58", 600: "#2AA876" },
        accent: "#5CB0C7",
        text: "#062823",
        muted: "#59706A",
        border: "#E6F4EE"
      },
      borderRadius: { lg: "12px" },
      boxShadow: {
        soft: "0 8px 24px rgba(16,24,32,0.08)",
        sm: "0 6px 14px rgba(16,24,32,0.06)",
        modal: "0 30px 60px rgba(10,14,18,0.18)"
      },
      keyframes: {
        shimmer: { "0%": { backgroundPosition: "200% 0" }, "100%": { backgroundPosition: "-200% 0" } },
        "slide-fade": { "0%": { opacity: "0", transform: "translateY(12px)" }, "100%": { opacity: "1", transform: "translateY(0)" } }
      },
      animation: { shimmer: "shimmer 1.1s linear infinite", "slide-fade": "slide-fade 420ms forwards" }
    }
  },
  plugins: []
};

/* src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

/* helpers */
.skeleton {
  @apply rounded-lg h-3 bg-gradient-to-r from-gray-200 via-gray-100 to-gray-200;
  background-size: 200% 100%;
  animation: shimmer 1.1s linear infinite;
}

/* accessibility */
@media (prefers-reduced-motion: reduce) {
  * { animation-duration: 0.001ms !important; transition-duration: 0.001ms !important; }
}

/* fallback keyframes in case Tailwind isn't built yet */
@keyframes shimmer { 0% { background-position: 200% 0 } 100% { background-position: -200% 0 } }
@keyframes slide-fade { 0% { opacity: 0; transform: translateY(12px) } 100% { opacity:1; transform: translateY(0)} }

// src/components/DemoAnimations.jsx
import React, { useState, useEffect } from "react";
import "../index.css";

export default function DemoAnimations() {
  const [modalOpen, setModalOpen] = useState(false);
  const [toastVisible, setToastVisible] = useState(false);
  const [loading, setLoading] = useState(false);
  const items = [
    "Paiement reçu — Contrat #2345",
    "Nouveau locataire ajouté — Appartement 2B",
    "Rendez-vous planifié — Visite 14h",
    "Proposition acceptée — Maison Yoff",
    "Mise en ligne d'un bien"
  ];

  useEffect(() => {
    if (!toastVisible) return;
    const t = setTimeout(() => setToastVisible(false), 2600);
    return () => clearTimeout(t);
  }, [toastVisible]);

  return (
    <div className="min-h-screen bg-bg p-6 text-text">
      <div className="max-w-5xl mx-auto grid md:grid-cols-[1fr_20rem] gap-6">
        <header className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-11 h-11 rounded-lg bg-primary text-white flex items-center justify-center font-bold shadow-sm">IM</div>
            <div>
              <h1 className="text-lg font-semibold">Gestion Immobilière — Animations</h1>
              <p className="text-sm text-muted">Palette: Minimal Green</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              className="bg-primary hover:bg-primary-600 text-white font-semibold px-4 py-2 rounded-lg shadow-sm active:scale-95 transition-transform"
              onClick={() => setModalOpen(true)}
            >
              Créer un bien
            </button>

            <button
              className="border border-border text-primary px-3 py-2 rounded-lg bg-transparent"
              onClick={() => { setLoading(true); setTimeout(()=> setLoading(false), 1200); }}
            >
              Simuler chargement
            </button>
          </div>
        </header>

        <main className="space-y-4">
          <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <article className="bg-surface rounded-lg p-4 border border-border transform transition hover:-translate-y-2 hover:shadow-soft">
              <h3 className="text-base font-semibold">Appartement 3 pièces</h3>
              <p className="text-sm text-muted">Dakar, Plateau — 80 m²</p>
              <div className="mt-3 flex gap-2">
                <button className="bg-primary text-white px-3 py-1 rounded-md active:scale-95 transition-transform">Voir</button>
                <button className="border border-border px-3 py-1 rounded-md text-primary">Favoris</button>
              </div>
            </article>

            <article className="bg-surface rounded-lg p-4 border border-border transform transition hover:-translate-y-2 hover:shadow-soft">
              <h3 className="text-base font-semibold">Maison avec jardin</h3>
              <p className="text-sm text-muted">Yoff — 200 m²</p>
              <div className="mt-3 flex gap-2">
                <button className="bg-primary text-white px-3 py-1 rounded-md active:scale-95 transition-transform">Détails</button>
                <button className="border border-border px-3 py-1 rounded-md text-primary">Contacter</button>
              </div>
            </article>
          </section>

          <section>
            <h3 className="text-sm font-medium mb-2">Activités récentes</h3>
            <div className="space-y-2">
              {loading
                ? Array.from({ length: 5 }).map((_, i) => (
                    <div key={i} className="p-3 bg-white/5 rounded-lg">
                      <div className="skeleton w-3/4" />
                    </div>
                  ))
                : items.map((t, i) => (
                    <div key={i} className="p-3 bg-white/5 rounded-lg animate-slide-fade" style={{ animationDelay: `${i*80}ms` }}>
                      {t}
                    </div>
                  ))}
            </div>
          </section>
        </main>

        <aside className="space-y-4">
          <div className="bg-surface p-4 rounded-lg border border-border shadow-sm">
            <h4 className="font-medium">Chargement (skeleton)</h4>
            <div className="mt-3 space-y-3">
              <div className="flex gap-3 items-center">
                <div className="w-12 h-12 rounded-lg skeleton" />
                <div className="flex-1 space-y-2">
                  <div className="skeleton w-3/5" />
                  <div className="skeleton w-1/3" />
                </div>
              </div>

              <div className="flex gap-3 items-center">
                <div className="w-12 h-12 rounded-lg skeleton" />
                <div className="flex-1 space-y-2">
                  <div className="skeleton w-2/3" />
                  <div className="skeleton w-2/5" />
                </div>
              </div>
            </div>
          </div>

          <div className="bg-surface p-4 rounded-lg border border-border shadow-sm">
            <h4 className="font-medium">Aperçu</h4>
            <p className="text-sm text-muted mb-3">Boutons, cartes, modal, toast.</p>

            <div className="flex flex-col gap-2">
              <button className="bg-primary text-white px-4 py-2 rounded-lg" onClick={() => setToastVisible(true)}>Montrer toast</button>
              <button className="border border-border px-4 py-2 rounded-lg text-primary" onClick={() => window.location.reload()}>Réinitialiser</button>
            </div>
          </div>
        </aside>
      </div>

      {/* Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/45" role="dialog" aria-modal="true" onClick={(e)=> e.target===e.currentTarget && setModalOpen(false)}>
          <div className="bg-surface rounded-xl p-5 w-full max-w-2xl shadow-modal border border-border transform transition">
            <h2 className="text-lg font-semibold">Créer un nouveau bien</h2>
            <p className="text-sm text-muted">Formulaire d'exemple</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-3">
              <input className="p-2 border border-border rounded-md" placeholder="Titre" />
              <input className="p-2 border border-border rounded-md" placeholder="Localité" />
              <input className="p-2 border border-border rounded-md" placeholder="Surface (m²)" />
              <input className="p-2 border border-border rounded-md" placeholder="Prix" />
            </div>
            <div className="flex justify-end gap-2 mt-4">
              <button className="px-4 py-2 rounded-md border border-border" onClick={()=> setModalOpen(false)}>Annuler</button>
              <button className="px-4 py-2 rounded-md bg-primary text-white" onClick={() => { setModalOpen(false); setToastVisible(true); }}>Enregistrer</button>
            </div>
          </div>
        </div>
      )}

      {/* Toast */}
      <div className={`fixed right-5 bottom-5 rounded-md px-4 py-2 text-white shadow-sm transform transition ${toastVisible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-3"}`} style={{ background: "#0E7A58" }}>
        Opération réussie
      </div>
    </div>
  );
}
