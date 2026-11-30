/*******************************************************************************
 * pa_bias.h -- PA bias / monitoring conversions and Idq calibration step logic.
 *
 * Header-only, C11 and C++ compatible, no HAL dependency, so the exact code the
 * firmware runs is also exercised by the host tests in ../tests.
 *
 * Hardware basis (RADAR_Main_Board.brd):
 *   - ADS7830 U10 (0x48), U88 (0x4A): PA drain current, INA241A3 (G=50) outputs
 *     through 1k/4.7nF RC.  U89 (0x49): temperature sensor inputs (TMP37 per
 *     firmware).
 *   - All three ADS7830s are run with the INTERNAL 2.5 V reference
 *     (PD mode IRON_ADON; REFIN/REFOUT pin carries only a 0.1 uF cap), so full
 *     scale is 2.5 V and 1 LSB = 2.5 V / 256.  The previous code scaled by
 *     3.3/255, which read 32 % high.
 *   - PA board shunt: 5 mOhm (see 10_Build/PROCUREMENT_PLAN.md, E2).
 ******************************************************************************/
#ifndef PA_BIAS_H
#define PA_BIAS_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ---------------------------------------------------------------- build config
 * AERIS_PA_BOARDS_FITTED
 *   0 = AERIS-10N: no external QPA2962 PA boards.  PA bias DACs, Idq ADCs and
 *       the 22 V PA rail are left untouched; PA health checks are skipped.
 *   1 = AERIS-10E: 16 PA boards fitted, Idq calibration runs at boot.
 * Override from the build (-DAERIS_PA_BOARDS_FITTED=1) for a 10E image.     */
#ifndef AERIS_PA_BOARDS_FITTED
#define AERIS_PA_BOARDS_FITTED 0
#endif

/* ---------------------------------------------------------------- ADC scaling */
#define ADS7830_VREF_V          2.5f
#define ADS7830_CODES           256.0f

/* ---------------------------------------------------------------- Idq sensing */
#define PA_INA241_GAIN          50.0f
#define PA_RSHUNT_OHM           0.005f

/* ---------------------------------------------------------------- calibration */
#define PA_IDQ_TARGET_A         1.680f  /* QPA2962 recommended Idq @ 22 V      */
#define PA_IDQ_TOL_A            0.200f  /* accept window: target +/- tol       */
#define PA_IDQ_ABORT_A          2.500f  /* hard stop, matches health check     */
#define PA_DAC_PINCHOFF         126u    /* Vg ~ -3.98 V, PA off                */
#define PA_DAC_MIN              38u     /* least-negative Vg allowed           */
#define PA_DAC_COARSE_STEP      4u
#define PA_DAC_FINE_STEP        1u
#define PA_CAL_MAX_ITERS        150u

/* ---------------------------------------------------------------- temperature */
#define TMP37_V_PER_C           0.020f  /* TMP37: 20 mV/degC, 0 V at 0 degC    */

static inline float ads7830_code_to_volts(uint8_t code)
{
    return (float)code * (ADS7830_VREF_V / ADS7830_CODES);
}

static inline float pa_idq_from_code(uint8_t code)
{
    return ads7830_code_to_volts(code) / (PA_INA241_GAIN * PA_RSHUNT_OHM);
}

static inline float tmp37_degc_from_code(uint8_t code)
{
    return ads7830_code_to_volts(code) / TMP37_V_PER_C;
}

typedef enum {
    PA_CAL_CONTINUE = 0,   /* write *dac, settle, re-measure, call again       */
    PA_CAL_CONVERGED,      /* Idq inside target window, keep *dac               */
    PA_CAL_OVERCURRENT,    /* Idq >= abort limit: caller must pinch off         */
    PA_CAL_DAC_LIMIT,      /* reached PA_DAC_MIN below window: channel faulty   */
} pa_cal_status_t;

/* One calibration decision.  Lower DAC code = less negative Vg = MORE current.
 *
 * Safety properties (tested in tests/test_bug12_pa_cal_loop_inverted.c):
 *   - never lowers the DAC (more current) once Idq is at or above the window;
 *   - above the window it backs off (raises the DAC, less current) one count;
 *   - steps coarse only while well below the window, fine near it;
 *   - never returns a DAC below PA_DAC_MIN or above PA_DAC_PINCHOFF;
 *   - any reading >= PA_IDQ_ABORT_A ends calibration with OVERCURRENT.      */
static inline pa_cal_status_t pa_cal_step(uint8_t *dac, float idq)
{
    const float lo = PA_IDQ_TARGET_A - PA_IDQ_TOL_A;
    const float hi = PA_IDQ_TARGET_A + PA_IDQ_TOL_A;

    if (idq >= PA_IDQ_ABORT_A) {
        return PA_CAL_OVERCURRENT;
    }
    if (idq > hi) {                          /* overshoot: back off */
        if (*dac < PA_DAC_PINCHOFF) {
            *dac = (uint8_t)(*dac + PA_DAC_FINE_STEP);
        }
        return PA_CAL_CONTINUE;
    }
    if (idq >= lo) {
        return PA_CAL_CONVERGED;
    }
    if (*dac <= PA_DAC_MIN) {
        return PA_CAL_DAC_LIMIT;
    }
    {
        /* Coarse until within 2 tolerances of the window floor, then fine. */
        uint8_t step = (idq < lo - 2.0f * PA_IDQ_TOL_A) ? PA_DAC_COARSE_STEP
                                                         : PA_DAC_FINE_STEP;
        uint8_t next = (*dac > (uint8_t)(PA_DAC_MIN + step))
                       ? (uint8_t)(*dac - step) : (uint8_t)PA_DAC_MIN;
        *dac = next;
    }
    return PA_CAL_CONTINUE;
}

#ifdef __cplusplus
}
#endif

#endif /* PA_BIAS_H */
