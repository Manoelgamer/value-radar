package com.manoelgamer.valueradar;

/** Regras de interpretação de relatório de bancos, em Java, espelhando backend/signals.py. */
public final class ReportDiagnostics {

    private ReportDiagnostics() {
    }

    public static final class Result {
        public final int score;
        public final String verdict;
        public final String[] signals;

        Result(int score, String verdict, String[] signals) {
            this.score = score;
            this.verdict = verdict;
            this.signals = signals;
        }
    }

    public static Result diagnose(double npl, double nplPrevious,
                                  double coverage, double coveragePrevious,
                                  double cet1, double cet1Previous,
                                  boolean guidanceCut) {
        java.util.List<String> signals = new java.util.ArrayList<>();
        int score = 50;
        double dnpl = npl - nplPrevious;
        double dcov = coverage - coveragePrevious;
        double dcet1 = cet1 - cet1Previous;

        if (dnpl > 0.5) {
            signals.add("Inadimplência piorando");
            score -= 15;
        }
        if (dnpl > 0 && dcov < 0) {
            signals.add("Colchão de provisões encolhendo");
            score -= 12;
        }
        if (dcet1 < -0.3) {
            signals.add("Capital regulatório sob pressão");
            score -= 10;
        }
        if (guidanceCut) {
            signals.add("Guidance revisado para baixo");
            score -= 10;
        }
        if (dnpl < -0.2 && dcov > 0) {
            signals.add("Qualidade da carteira melhorou");
            score += 8;
        }

        score = Math.max(0, Math.min(100, score));
        String verdict = score >= 65 ? "bom" : (score >= 45 ? "atenção" : "ruim");
        return new Result(score, verdict, signals.toArray(new String[0]));
    }
}
