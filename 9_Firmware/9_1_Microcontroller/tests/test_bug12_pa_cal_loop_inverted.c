/*******************************************************************************
 * test_bug12_pa_cal_loop_inverted.c
 *
 * Bug #12 (FIXED earlier): loop condition was inverted.
 * F2 (this revision): the post-#12 loop only ever lowered the DAC (more
 *   current) and kept going while |Idq - 1.68| > 0.2, so one coarse step past
 *   1.88 A drove the PA to the DAC limit (full current, no RF).
 *
 * This test exercises the REAL decision function pa_cal_step() from
 * 9_1_1_C_Cpp_Libraries/pa_bias.h against simulated PA transfer curves.
 ******************************************************************************/
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "pa_bias.h"

/* Run the same loop structure main.cpp uses; return final status. */
static pa_cal_status_t run_cal(float (*pa)(uint8_t), uint8_t *dac_out, float *idq_out,
                               float *peak_idq)
{
    uint8_t dac = PA_DAC_PINCHOFF;
    float idq = pa(dac);
    pa_cal_status_t st = PA_CAL_CONTINUE;
    unsigned iters = 0;
    *peak_idq = idq;
    while (iters++ < PA_CAL_MAX_ITERS) {
        uint8_t before = dac;
        st = pa_cal_step(&dac, idq);
        if (st != PA_CAL_CONTINUE) break;
        assert(dac >= PA_DAC_MIN && dac <= PA_DAC_PINCHOFF);
        /* never push MORE current while at/above the window floor */
        if (idq >= PA_IDQ_TARGET_A - PA_IDQ_TOL_A) assert(dac >= before);
        idq = pa(dac);
        if (idq > *peak_idq) *peak_idq = idq;
    }
    if (iters > PA_CAL_MAX_ITERS) st = PA_CAL_CONTINUE; /* iteration limit */
    *dac_out = dac;
    *idq_out = idq;
    return st;
}

/* Gentle PA: 0.03 A per DAC count below threshold code 110. */
static float pa_gentle(uint8_t d) { return d >= 110 ? 0.0f : 0.03f * (110 - d); }
/* Steep PA: 0.35 A per count below 75 (old 4-count step jumped 1.4 A). */
static float pa_steep(uint8_t d)  { return d >= 75 ? 0.0f : 0.35f * (75 - d); }
/* Weak/faulty PA: never reaches target. */
static float pa_weak(uint8_t d)   { return d >= 100 ? 0.0f : 0.01f * (100 - d); }
/* Shorted PA: overcurrent as soon as gate opens. */
static float pa_short(uint8_t d)  { return d >= 120 ? 0.0f : 3.0f; }

int main(void)
{
    uint8_t dac; float idq, peak;
    printf("=== F2: PA Idq calibration (pa_bias.h) ===\n");

    printf("  Gentle PA converges inside window... ");
    assert(run_cal(pa_gentle, &dac, &idq, &peak) == PA_CAL_CONVERGED);
    assert(fabsf(idq - PA_IDQ_TARGET_A) <= PA_IDQ_TOL_A);
    printf("DAC=%u Idq=%.3f PASS\n", dac, idq);

    printf("  Steep PA never runs away past abort... ");
    pa_cal_status_t st = run_cal(pa_steep, &dac, &idq, &peak);
    assert(peak < PA_IDQ_ABORT_A + 0.36f);        /* at most one fine step past */
    assert(st == PA_CAL_CONVERGED || st == PA_CAL_CONTINUE || st == PA_CAL_OVERCURRENT);
    assert(dac > PA_DAC_MIN);                      /* old code ended at 38 */
    printf("status=%d DAC=%u Idq=%.3f peak=%.3f PASS\n", st, dac, idq, peak);

    printf("  Weak PA stops at DAC limit (caller pinches off)... ");
    assert(run_cal(pa_weak, &dac, &idq, &peak) == PA_CAL_DAC_LIMIT);
    assert(dac == PA_DAC_MIN);
    printf("PASS\n");

    printf("  Shorted PA aborts on overcurrent... ");
    assert(run_cal(pa_short, &dac, &idq, &peak) == PA_CAL_OVERCURRENT);
    printf("PASS\n");

    printf("  Overshoot backs off (raises DAC)... ");
    dac = 60;
    assert(pa_cal_step(&dac, 2.0f) == PA_CAL_CONTINUE && dac == 61);
    printf("PASS\n");

    printf("  Window edges... ");
    dac = 80; assert(pa_cal_step(&dac, 1.480f) == PA_CAL_CONVERGED && dac == 80);
    dac = 80; assert(pa_cal_step(&dac, 1.880f) == PA_CAL_CONVERGED && dac == 80);
    dac = 80; assert(pa_cal_step(&dac, 1.479f) == PA_CAL_CONTINUE && dac == 79); /* fine */
    dac = 80; assert(pa_cal_step(&dac, 0.500f) == PA_CAL_CONTINUE && dac == 76); /* coarse */
    dac = 40; assert(pa_cal_step(&dac, 0.500f) == PA_CAL_CONTINUE && dac == PA_DAC_MIN);
    printf("PASS\n");

    printf("\n=== F2: ALL TESTS PASSED ===\n\n");
    return 0;
}
