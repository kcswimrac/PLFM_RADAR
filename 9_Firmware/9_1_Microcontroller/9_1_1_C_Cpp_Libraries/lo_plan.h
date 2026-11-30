/*******************************************************************************
 * lo_plan.h -- TX/RX LO frequency plan (build-time selectable).
 *
 * Signal chain (unchanged by the plan):
 *   DAC chirp 10-30 MHz -> LTC5552 double-balanced up-conversion with TX LO
 *   (both sidebands radiate) -> target -> down-conversion with RX LO ->
 *   IF 130-150 MHz (upper sideband) -> IF BPF tuned ~142 MHz -> AD9484 ->
 *   DDC at 120 MHz -> 10-30 MHz, matched against the reference chirp.
 *   This requires TX_LO - RX_LO = 120 MHz.
 *
 * AERIS_LO_PLAN
 *   0 = upstream: TX 10.500 GHz, RX 10.380 GHz.
 *       Wanted TX sideband 10.51-10.53 GHz is OUTSIDE the 10.0-10.5 GHz US
 *       amateur band; TX VCO (2 x LO) = 21.000 GHz = ADF4382A_VCO_FREQ_MAX.
 *   1 = in-band: TX 10.400 GHz, RX 10.280 GHz.
 *       Radiated: 10.37-10.39 (LSB), 10.400 (LO leakage), 10.41-10.43 (USB),
 *       all inside 10.0-10.5 GHz; TX VCO 20.8 GHz.
 *
 * Whoever changes the plan must also set the host GUI carrier
 * (9_3_GUI/v7/models.py center_freq_hz and system_frequency) to
 * AERIS_RF_CENTER_HZ so Doppler-to-velocity scaling stays exact.
 * Licensing and radiated-test authorization are the operator's
 * responsibility; this file only moves the frequencies.
 ******************************************************************************/
#ifndef LO_PLAN_H
#define LO_PLAN_H

#ifndef AERIS_LO_PLAN
#define AERIS_LO_PLAN 0
#endif

#if AERIS_LO_PLAN == 0
#define TX_FREQ_HZ       10500000000ULL /* 10.500 GHz */
#define RX_FREQ_HZ       10380000000ULL /* 10.380 GHz */
#elif AERIS_LO_PLAN == 1
#define TX_FREQ_HZ       10400000000ULL /* 10.400 GHz */
#define RX_FREQ_HZ       10280000000ULL /* 10.280 GHz */
#else
#error "AERIS_LO_PLAN must be 0 (upstream) or 1 (in-band)"
#endif

#define AERIS_IF_OFFSET_HZ   120000000ULL   /* TX_LO - RX_LO, = DDC IF_FREQ    */
#define AERIS_CHIRP_LO_HZ     10000000ULL   /* plfm_chirp_controller F_END      */
#define AERIS_CHIRP_HI_HZ     30000000ULL   /* plfm_chirp_controller F_START    */
#define AERIS_RF_CENTER_HZ   (TX_FREQ_HZ + (AERIS_CHIRP_LO_HZ + AERIS_CHIRP_HI_HZ) / 2)

#endif /* LO_PLAN_H */
