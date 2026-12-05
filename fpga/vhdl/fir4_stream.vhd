-- SPDX-License-Identifier: CERN-OHL-S-2.0
-- Copyright (C) 2026 Milan Nikolic
--
-- This source is licensed under CERN-OHL-S v2.0. A copy of the license is
-- available at https://ohwr.org/cern_ohl_s_v2.txt.

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity fir4_stream is
    generic (
        DATA_WIDTH : positive := 16;
        COEFF_WIDTH : positive := 8;
        COEFF_0 : integer := 1;
        COEFF_1 : integer := 2;
        COEFF_2 : integer := 2;
        COEFF_3 : integer := 1
    );
    port (
        clk : in std_logic;
        reset : in std_logic;
        sample_valid : in std_logic;
        sample_in : in signed(DATA_WIDTH - 1 downto 0);
        sample_out_valid : out std_logic;
        sample_out : out signed(DATA_WIDTH + COEFF_WIDTH + 1 downto 0)
    );
end entity fir4_stream;

architecture rtl of fir4_stream is
    constant OUTPUT_WIDTH : positive := DATA_WIDTH + COEFF_WIDTH + 2;
    type history_t is array (0 to 2) of signed(DATA_WIDTH - 1 downto 0);

    signal history : history_t := (others => (others => '0'));
begin
    assert DATA_WIDTH <= 30 and COEFF_WIDTH <= 30
        report "DATA_WIDTH and COEFF_WIDTH must be at most 30"
        severity failure;
    assert COEFF_0 >= -(2 ** (COEFF_WIDTH - 1))
        and COEFF_0 <= (2 ** (COEFF_WIDTH - 1)) - 1
        and COEFF_1 >= -(2 ** (COEFF_WIDTH - 1))
        and COEFF_1 <= (2 ** (COEFF_WIDTH - 1)) - 1
        and COEFF_2 >= -(2 ** (COEFF_WIDTH - 1))
        and COEFF_2 <= (2 ** (COEFF_WIDTH - 1)) - 1
        and COEFF_3 >= -(2 ** (COEFF_WIDTH - 1))
        and COEFF_3 <= (2 ** (COEFF_WIDTH - 1)) - 1
        report "FIR coefficients must fit in signed COEFF_WIDTH"
        severity failure;

    process (clk)
        variable accumulator : signed(OUTPUT_WIDTH - 1 downto 0);
    begin
        if rising_edge(clk) then
            if reset = '1' then
                history <= (others => (others => '0'));
                sample_out <= (others => '0');
                sample_out_valid <= '0';
            else
                sample_out_valid <= sample_valid;

                if sample_valid = '1' then
                    accumulator := resize(
                        sample_in * to_signed(COEFF_0, COEFF_WIDTH),
                        OUTPUT_WIDTH
                    );
                    accumulator := accumulator + resize(
                        history(0) * to_signed(COEFF_1, COEFF_WIDTH),
                        OUTPUT_WIDTH
                    );
                    accumulator := accumulator + resize(
                        history(1) * to_signed(COEFF_2, COEFF_WIDTH),
                        OUTPUT_WIDTH
                    );
                    accumulator := accumulator + resize(
                        history(2) * to_signed(COEFF_3, COEFF_WIDTH),
                        OUTPUT_WIDTH
                    );

                    sample_out <= accumulator;
                    history(2) <= history(1);
                    history(1) <= history(0);
                    history(0) <= sample_in;
                end if;
            end if;
        end if;
    end process;
end architecture rtl;
