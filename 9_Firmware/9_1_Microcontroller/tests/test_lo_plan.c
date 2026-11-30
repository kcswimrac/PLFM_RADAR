/*******************************************************************************
 * test_lo_plan.c -- invariants of lo_plan.h, built once per AERIS_LO_PLAN.
 *   - TX_LO - RX_LO = 120 MHz (IF chain / DDC unchanged)
 *   - TX and RX VCO (2 x LO, ADF4382A /2 output) inside 11.5-21.0 GHz
 *   - plan 1: every radiated component (both sidebands + LO leakage)
 *     inside 10.0-10.5 GHz
 ******************************************************************************/
#include <assert.h>
#include <stdio.h>
#include "lo_plan.h"

#define VCO_MIN 11500000000ULL   /* adf4382.h ADF4382A_VCO_FREQ_MIN */
#define VCO_MAX 21000000000ULL   /* adf4382.h ADF4382A_VCO_FREQ_MAX */

int main(void)
{
    printf("=== LO plan %d: TX %llu Hz, RX %llu Hz ===\n", AERIS_LO_PLAN,
           (unsigned long long)TX_FREQ_HZ, (unsigned long long)RX_FREQ_HZ);
    assert(TX_FREQ_HZ - RX_FREQ_HZ == AERIS_IF_OFFSET_HZ);
    assert(2 * TX_FREQ_HZ >= VCO_MIN && 2 * TX_FREQ_HZ <= VCO_MAX);
    assert(2 * RX_FREQ_HZ >= VCO_MIN && 2 * RX_FREQ_HZ <= VCO_MAX);
#if AERIS_LO_PLAN == 1
    assert(TX_FREQ_HZ - AERIS_CHIRP_HI_HZ >= 10000000000ULL);   /* LSB low edge  */
    assert(TX_FREQ_HZ + AERIS_CHIRP_HI_HZ <= 10500000000ULL);   /* USB high edge */
    assert(2 * TX_FREQ_HZ < VCO_MAX);                            /* VCO margin    */
#endif
    printf("  RF centre (GUI carrier) = %llu Hz\n", (unsigned long long)AERIS_RF_CENTER_HZ);
    printf("=== LO plan %d: ALL TESTS PASSED ===\n\n", AERIS_LO_PLAN);
    return 0;
}
