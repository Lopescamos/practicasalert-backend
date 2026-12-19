from __future__ import annotations

from notification.domain.model.aggregates.notification_digest import NotificationDigest


class DigestMessageComposer:
    """Qué se envía (depende del dominio). Cómo se transporta lo decide infrastructure."""

    @staticmethod
    def compose(digest: NotificationDigest) -> str:
        if digest.is_empty:
            return "No hay ofertas nuevas en este ciclo."
        header = f"*PracticasAlert* — {len(digest.ofertas)} ofertas nuevas\n"
        lines = []
        for o in digest.visibles:
            score = f" (score {o.score.value:.2f})" if o.score is not None else ""
            lines.append(f"• [{o.titulo}]({o.url}) — {o.empresa}{score}")
        if digest.restantes:
            lines.append(f"\n_y {digest.restantes} más…_")
        return header + "\n".join(lines)
