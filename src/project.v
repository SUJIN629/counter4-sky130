/*
 * 4-bit synchronous loadable counter for Tiny Tapeout SKY130
  * SPDX-License-Identifier: Apache-2.0
   *
    * Pin assignment:
     *   ui_in[0]  = en    count enable (active high)
      *   ui_in[1]  = load  synchronous load enable (priority over count)
       *   ui_in[5:2]= din[3:0] load data
        *   uo_out[3:0] = dout[3:0] counter value
         *   uo_out[4]   = tc        terminal count (1 when dout==15 and en)
          *   clk, rst_n provided by the Tiny Tapeout framework
           */

`default_nettype none

module tt_um_counter4_sujin629 (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,    // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,    // IOs: Enable path (active high: 0=input, 1=output)
        input  wire       ena,       // always 1 when the design is powered, ignored
        input  wire       clk,       // clock
        input  wire       rst_n      // reset_n - low to reset
);

    wire       en   = ui_in[0];
    wire       load = ui_in[1];
    wire [3:0] din  = ui_in[5:2];

    reg  [3:0] dout;
        wire       tc;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
                        dout <= 4'h0;
        end else if (load) begin
                        dout <= din;
        end else if (en) begin
                        dout <= dout + 4'h1;
        end else begin
                        dout <= dout;
        end
    end

    assign tc = (dout == 4'hF) && en;

    assign uo_out[3:0] = dout;
    assign uo_out[4]   = tc;
    assign uo_out[7:5] = 3'b000;

        assign uio_out = 8'h00;
        assign uio_oe  = 8'h00;

    wire _unused = &{uio_in, ena, 1'b0};

endmodule
