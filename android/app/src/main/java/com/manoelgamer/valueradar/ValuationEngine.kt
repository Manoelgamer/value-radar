package com.manoelgamer.valueradar

import kotlin.math.sqrt

/** Motor de valuation em Kotlin, espelhando backend/valuation.py. */
object ValuationEngine {

    data class FairValue(
        val base: Double,
        val low: Double,
        val high: Double,
        val methods: List<Pair<String, Double>>
    )

    private val defaultWeights = mapOf(
        "graham" to 0.15,
        "ddm" to 0.25,
        "graham_growth" to 0.10,
        "pl_normalizado" to 0.10,
        "pvpa" to 0.20,
        "consenso" to 0.20
    )

    fun grahamNumber(lpa: Double, vpa: Double): Double? =
        if (lpa > 0 && vpa > 0) sqrt(22.5 * lpa * vpa) else null

    fun gordon(dividend: Double, requiredReturn: Double, growth: Double): Double? =
        if (dividend > 0 && requiredReturn > growth) dividend / (requiredReturn - growth) else null

    fun fairBand(values: List<Pair<String, Double>>): FairValue? {
        val valid = values.filter { it.second > 0 && it.second.isFinite() }
        if (valid.isEmpty()) return null
        var sum = 0.0
        var weightSum = 0.0
        valid.forEach { (name, value) ->
            val w = defaultWeights[name] ?: 0.0
            if (w > 0) {
                sum += value * w
                weightSum += w
            }
        }
        if (weightSum == 0.0) return null
        val base = sum / weightSum
        return FairValue(base, base * 0.85, base * 1.15, valid)
    }
}
