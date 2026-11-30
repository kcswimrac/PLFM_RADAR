// test_beam_cal.cpp -- F11 channel register mapping and F9 per-element phase
// calibration in ADAR1000Manager (real library code, mocked SPI).
#include <cassert>
#include <cstdio>
#include <cstring>
#include <cmath>
extern "C" {
#include "stm32_hal_mock.h"
}
#include "ADAR1000_Manager.h"

// adarWrite frame: [ (dev<<5) | addr[12:8], addr[7:0], data ]
static unsigned addr_of(int i) { return ((mock_spi_tx_log[i][0] & 0x1F) << 8) | mock_spi_tx_log[i][1]; }
static unsigned data_of(int i) { return mock_spi_tx_log[i][2]; }
static unsigned dev_of(int i)  { return (mock_spi_tx_log[i][0] >> 5) & 0x03; }

static void test_channel_mapping()
{
    printf("  F11 channel -> register mapping... ");
    ADAR1000Manager m;
    const unsigned tx_i[4] = {REG_CH1_TX_PHS_I, REG_CH1_TX_PHS_I + 2, REG_CH1_TX_PHS_I + 4, REG_CH1_TX_PHS_I + 6};
    for (int ch = 1; ch <= 4; ch++) {
        spy_reset();
        m.adarSetTxPhase(0, ch, 0, BROADCAST_OFF);
        assert(mock_spi_tx_count == 3);              // I, Q, LOAD_WORKING
        assert(addr_of(0) == tx_i[ch - 1]);
        assert(addr_of(1) == tx_i[ch - 1] + 1);
        spy_reset();
        m.adarSetRxPhase(0, ch, 0, BROADCAST_OFF);
        assert(addr_of(0) == (unsigned)(REG_CH1_RX_PHS_I + 2 * (ch - 1)));
        spy_reset();
        m.adarSetRxVgaGain(0, ch, 7, BROADCAST_OFF);
        assert(addr_of(0) == (unsigned)(REG_CH1_RX_GAIN + (ch - 1)) && data_of(0) == 7);
        spy_reset();
        m.adarSetTxVgaGain(0, ch, 9, BROADCAST_OFF);
        assert(addr_of(0) == (unsigned)(REG_CH1_TX_GAIN + (ch - 1)) && data_of(0) == 9);
    }
    printf("PASS\n");
}

static void test_cal_applied_and_wraps()
{
    printf("  F9 calibration applied per element, mod 128... ");
    ADAR1000Manager m;
    uint8_t tx[16] = {0}, rx[16] = {0};
    tx[5] = 10;                // element 5 = device 1, channel 2
    rx[15] = 20;               // element 15 = device 3, channel 4
    m.setPhaseCalibration(tx, rx);

    spy_reset();
    m.adarSetTxPhase(1, 2, 0, BROADCAST_OFF);       // expect VM[10]
    assert(data_of(0) == ADAR1000Manager::VM_I[10] && data_of(1) == ADAR1000Manager::VM_Q[10]);
    assert(dev_of(0) == 1);
    spy_reset();
    m.adarSetTxPhase(1, 1, 0, BROADCAST_OFF);       // element 4, no offset
    assert(data_of(0) == ADAR1000Manager::VM_I[0]);
    spy_reset();
    m.adarSetRxPhase(3, 4, 120, BROADCAST_OFF);     // 120 + 20 = 140 -> 12
    assert(data_of(0) == ADAR1000Manager::VM_I[12] && data_of(1) == ADAR1000Manager::VM_Q[12]);
    printf("PASS\n");
}

static void test_pattern16_uses_element_order()
{
    printf("  setCustomBeamPattern16 element k -> dev k/4, ch k%%4+1... ");
    ADAR1000Manager m;
    uint8_t pat[16];
    for (int k = 0; k < 16; k++) pat[k] = (uint8_t)(k * 3);
    spy_reset();
    m.setCustomBeamPattern16(pat, ADAR1000Manager::BeamDirection::TX);
    assert(mock_spi_tx_count == 16 * 3);
    for (int k = 0; k < 16; k++) {
        int i = 3 * k;
        assert((int)dev_of(i) == k / 4);
        assert(addr_of(i) == (unsigned)(REG_CH1_TX_PHS_I + 2 * (k % 4)));
        assert(data_of(i) == ADAR1000Manager::VM_I[k * 3]);
    }
    printf("PASS\n");
}

static void test_phase16_ramp()
{
    printf("  calculatePhaseSettings16 ramp... ");
    uint8_t p[16];
    ADAR1000Manager::calculatePhaseSettings16(0.0f, p);
    for (int k = 0; k < 16; k++) assert(p[k] == 0);
    ADAR1000Manager::calculatePhaseSettings16(30.0f, p);   // 64*sin30 = 32 codes/element
    for (int k = 0; k < 16; k++) assert(p[k] == (uint8_t)((32 * k) % 128));
    ADAR1000Manager::calculatePhaseSettings16(-30.0f, p);
    for (int k = 0; k < 16; k++) assert(p[k] == (uint8_t)((128 - (32 * k) % 128) % 128));
    printf("PASS\n");
}

int main()
{
    printf("=== F9/F11: ADAR1000 channel mapping and phase calibration ===\n");
    test_channel_mapping();
    test_cal_applied_and_wraps();
    test_pattern16_uses_element_order();
    test_phase16_ramp();
    printf("=== F9/F11: ALL TESTS PASSED ===\n\n");
    return 0;
}
