`timescale 1ns / 1ps
// tb_rf_switch_hold.v -- radar_system_top_50t RF_SWITCH_MODE (AERIS-10N vs 10E)
//   MODE=1: fpga_rf_switch held 0 whatever the core drives.
//   MODE=2: fpga_rf_switch held 1.
//   MODE=0: fpga_rf_switch follows the core (per-chirp TX/RX select).
module tb_rf_switch_hold;
    wire sw_10n, sw_10e, sw_10n_hi;
    radar_system_top_50t #(.RF_SWITCH_MODE(1)) dut_10n    (.fpga_rf_switch(sw_10n));
    radar_system_top_50t #(.RF_SWITCH_MODE(0)) dut_10e    (.fpga_rf_switch(sw_10e));
    radar_system_top_50t #(.RF_SWITCH_MODE(2)) dut_10n_hi (.fpga_rf_switch(sw_10n_hi));
    integer errors = 0;
    task check(input cond, input [255:0] msg);
        begin
            if (cond) $display("[PASS] %0s", msg);
            else begin $display("[FAIL] %0s", msg); errors = errors + 1; end
        end
    endtask
    initial begin
        force dut_10n.rf_switch_core = 1'b1;
        force dut_10e.rf_switch_core = 1'b1;
        force dut_10n_hi.rf_switch_core = 1'b0;
        #10;
        check(sw_10n_hi === 1'b1, "10N hi: core=0 -> switch held 1");
        check(sw_10n === 1'b0, "10N: core=1 -> switch held 0");
        check(sw_10e === 1'b1, "10E: core=1 -> switch 1");
        force dut_10n.rf_switch_core = 1'b0;
        force dut_10e.rf_switch_core = 1'b0;
        #10;
        check(sw_10n === 1'b0, "10N: core=0 -> switch 0");
        check(sw_10e === 1'b0, "10E: core=0 -> switch 0");
        $display("errors=%0d", errors);
        $finish;
    end
endmodule
