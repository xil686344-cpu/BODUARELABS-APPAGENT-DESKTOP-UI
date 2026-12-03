package com.boduarelabs.appagent

/** Esegue i passi sul servizio. Ritorna una riga di log per passo. */
object Executor {

    fun run(steps: List<Step>, log: (String) -> Unit) {
        val svc = AgentService.instance
        if (svc == null) {
            log("ERRORE: abilita AppAgent in Impostazioni > Accessibilità")
            return
        }
        steps.forEachIndexed { i, s ->
            val label = "${i + 1}. $s"
            val res = try {
                when (s.action) {
                    "click" -> if (svc.tap(s.x, s.y)) "ok" else "gesto rifiutato"
                    "type" -> if (svc.inputText(s.text)) "ok" else "campo non focalizzato"
                    "key" -> "key ${s.key} (usa type per il testo)"
                    "wait" -> {
                        Thread.sleep((s.seconds * 1000).toLong())
                        "ok"
                    }
                    else -> "azione sconosciuta"
                }
            } catch (e: Exception) {
                "ERRORE: ${e.message}"
            }
            log("$label -> $res")
        }
    }
}
