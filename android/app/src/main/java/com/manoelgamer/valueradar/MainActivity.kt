package com.manoelgamer.valueradar

import android.app.Activity
import android.os.Bundle
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast

class MainActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val webView = findViewById<WebView>(R.id.webview)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        webView.webViewClient = WebViewClient()
        webView.loadUrl("file:///android_asset/index.html")

        // Integração nativa: mesma regra do backend, executada em Java.
        val sample = ReportDiagnostics.diagnose(
            6.08, 4.51,   // NPL >90d atual/anterior
            138.0, 148.0, // cobertura
            10.80, 11.16, // CET1
            true          // guidance cortado
        )
        Toast.makeText(this, "Diagnóstico de exemplo: ${sample.verdict} (${sample.score}/100)", Toast.LENGTH_SHORT).show()
    }
}
