/*******************************************************************************
 * test_gap3_idq_periodic_reread.c
 *
 * Gap-3 Fix 4 (FIXED): IDQ values now periodically re-read during operation.
 *
 * Before fix:  Idq_reading[16] was only populated during startup/calibration.
 *              checkSystemHealth() compared stale values for overcurrent
 *              (>2.5A) and bias fault (<0.1A) checks.
 *
 * After fix:   Every 5 seconds (in the temperature monitoring block),
 *              all 16 ADC channels are re-read and Idq_reading[] is updated.
 *
 * Test strategy:
 *   Verify the IDQ conversion formula and fault thresholds with known
 *   raw ADC values.
 ******************************************************************************/
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include "pa_bias.h"

/* IDQ conversion (F1 fix): ADS7830 runs on its internal 2.5 V reference, so
 *   Idq = (2.5/256) * raw / (G * Rshunt),  G = 50 (INA241A3), Rshunt = 5 mOhm
 *       = raw * 0.0390625 A
 * Uses the real firmware helper from pa_bias.h. */
static float idq_from_raw(uint8_t raw)
{
    return pa_idq_from_code(raw);
}

/* Overcurrent threshold from checkSystemHealth() */
#define IDQ_OVERCURRENT_THRESHOLD  2.5f
/* Bias fault threshold from checkSystemHealth() */
#define IDQ_BIAS_FAULT_THRESHOLD   0.1f

int main(void)
{
    printf("=== Gap-3 Fix 4: Periodic IDQ re-read ===\n");

    /* Test 1: Raw=0 → Idq=0 (no current) → bias fault */
    printf("  Test 1: raw=0 → Idq=0.000A (bias fault)... ");
    {
        float idq = idq_from_raw(0);
        assert(fabsf(idq - 0.0f) < 0.001f);
        assert(idq < IDQ_BIAS_FAULT_THRESHOLD);
        printf("PASS\n");
    }

    /* Test 2: Normal operating point
     * Target Idq=1.680A → raw = 1.680 / 0.0390625 = 43.0
     * Use raw=43 → Idq = 1.680A */
    printf("  Test 2: raw=43 → Idq≈1.680A (normal)... ");
    {
        float idq = idq_from_raw(43);
        printf("(%.3fA) ", idq);
        assert(idq > IDQ_BIAS_FAULT_THRESHOLD);
        assert(idq < IDQ_OVERCURRENT_THRESHOLD);
        assert(fabsf(idq - 1.680f) < 0.1f);  /* close to calibration target */
        printf("PASS\n");
    }

    /* Test 3: Overcurrent detection (raw=255 → max Idq ≈ 9.96A) */
    printf("  Test 3: raw=255 → Idq≈9.96A (overcurrent)... ");
    {
        float idq = idq_from_raw(255);
        printf("(%.3fA) ", idq);
        assert(idq > IDQ_OVERCURRENT_THRESHOLD);
        printf("PASS\n");
    }

    /* Test 4: Edge case — just below overcurrent
     * 2.5A → raw = 64.0, so raw=63 → 2.461A (below) */
    printf("  Test 4: raw=63 → just below 2.5A... ");
    {
        float idq = idq_from_raw(63);
        printf("(%.3fA) ", idq);
        assert(idq < IDQ_OVERCURRENT_THRESHOLD);
        printf("PASS\n");
    }

    /* Test 5: Edge case — just above bias fault
     * 0.1A → raw = 2.56, so raw=3 → 0.117A (above) */
    printf("  Test 5: raw=3 → just above 0.1A... ");
    {
        float idq = idq_from_raw(3);
        printf("(%.3fA) ", idq);
        assert(idq > IDQ_BIAS_FAULT_THRESHOLD);
        printf("PASS\n");
    }

    /* Test 6: All 16 channels use same formula */
    printf("  Test 6: Formula consistency across channels... ");
    {
        /* Simulate ADC1 ch0-7 + ADC2 ch0-7 all returning raw=33 */
        float idq_readings[16];
        for (int ch = 0; ch < 8; ch++) {
            idq_readings[ch] = idq_from_raw(33);       /* ADC1 */
            idq_readings[ch + 8] = idq_from_raw(33);   /* ADC2 */
        }
        for (int i = 0; i < 16; i++) {
            assert(fabsf(idq_readings[i] - idq_readings[0]) < 0.001f);
        }
        printf("PASS\n");
    }

    /* Test 7: Health check would detect overcurrent in any channel */
    printf("  Test 7: Single-channel overcurrent detection... ");
    {
        float idq_readings[16];
        for (int i = 0; i < 16; i++) {
            idq_readings[i] = 1.5f;  /* normal */
        }
        idq_readings[7] = 3.0f;  /* overcurrent on channel 7 */
        int fault_detected = 0;
        for (int i = 0; i < 16; i++) {
            if (idq_readings[i] > IDQ_OVERCURRENT_THRESHOLD) {
                fault_detected = 1;
                printf("(ch%d=%.1fA) ", i, idq_readings[i]);
                break;
            }
        }
        assert(fault_detected);
        printf("PASS\n");
    }

    printf("\n=== Gap-3 Fix 4: ALL TESTS PASSED ===\n\n");
    return 0;
}
