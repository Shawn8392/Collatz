import CheckCore
import Mathlib.Tactic.IntervalCases
import Run.M001P00
import Run.M002P00
import Run.M003P00
import Run.M004P00
import Run.M005P00
import Run.M006P00
import Run.M007P00
import Run.M008P00
import Run.M009P00
import Run.M010P00
import Run.M011P00
import Run.M012P00
import Run.M013P00
import Run.M014P00
import Run.M015P00
import Run.M016P00
import Run.M017P00
import Run.M018P00
import Run.M019P00
import Run.M020P00
import Run.M021P00
import Run.M022P00
import Run.M023P00
import Run.M024P00
import Run.M025P00
import Run.M026P00
import Run.M027P00
import Run.M028P00
import Run.M029P00
import Run.M030P00
import Run.M031P00
import Run.M032P00
import Run.M033P00
import Run.M034P00
import Run.M035P00
import Run.M036P00
import Run.M037P00
import Run.M038P00
import Run.M039P00
import Run.M040P00
import Run.M041P00
import Run.M042P00
import Run.M043P00
import Run.M044P00
import Run.M045P00
import Run.M046P00
import Run.M047P00
import Run.M048P00
import Run.M049P00
import Run.M050P00
import Run.M051P00
import Run.M052P00
import Run.M053P00
import Run.M054P00
import Run.M055P00
import Run.M056P00
import Run.M057P00
import Run.M058P00
import Run.M059P00
import Run.M060P00
import Run.M061P00
import Run.M062P00
import Run.M063P00
import Run.M064P00
import Run.M065P00
import Run.M066P00
import Run.M067P00
import Run.M068P00
import Run.M069P00
import Run.M070P00
import Run.M071P00
import Run.M072P00
import Run.M073P00
import Run.M074P00
import Run.M075P00
import Run.M076P00
import Run.M077P00
import Run.M078P00
import Run.M079P00
import Run.M080P00
import Run.M081P00
import Run.M082P00
import Run.M083P00
import Run.M084P00
import Run.M085P00
import Run.M086P00
import Run.M087P00
import Run.M088P00
import Run.M089P00
import Run.M090P00
import Run.M091P00
import Run.M092P00
import Run.M093P00
import Run.M094P00
import Run.M095P00
import Run.M096P00
import Run.M097P00
import Run.M098P00
import Run.M099P00
import Run.M100P00
import Run.M101P00
import Run.M102P00
import Run.M103P00
import Run.M104P00
import Run.M105P00
import Run.M106P00
import Run.M107P00
import Run.M108P00
import Run.M109P00
import Run.M110P00
import Run.M111P00
import Run.M112P00
import Run.M113P00
import Run.M114P00
import Run.M115P00
import Run.M116P00
import Run.M117P00
import Run.M118P00
import Run.M118P01
import Run.M118P02
import Run.M118P03
import Run.M119P00
import Run.M119P01
import Run.M119P02
import Run.M119P03
import Run.M120P00
import Run.M120P01
import Run.M120P02
import Run.M120P03
import Run.M121P00
import Run.M121P01
import Run.M121P02
import Run.M121P03
import Run.M122P00
import Run.M122P01
import Run.M122P02
import Run.M122P03
import Run.M122P04
import Run.M122P05
import Run.M122P06
import Run.M122P07
import Run.M123P00
import Run.M123P01
import Run.M123P02
import Run.M123P03
import Run.M123P04
import Run.M123P05
import Run.M123P06
import Run.M123P07
import Run.M124P00
import Run.M124P01
import Run.M124P02
import Run.M124P03
import Run.M124P04
import Run.M124P05
import Run.M124P06
import Run.M124P07
import Run.M125P00
import Run.M125P01
import Run.M125P02
import Run.M125P03
import Run.M125P04
import Run.M125P05
import Run.M125P06
import Run.M125P07
import Run.M126P00
import Run.M126P01
import Run.M126P02
import Run.M126P03
import Run.M126P04
import Run.M126P05
import Run.M126P06
import Run.M126P07
import Run.M126P08
import Run.M126P09
import Run.M126P10
import Run.M126P11
import Run.M126P12
import Run.M126P13
import Run.M126P14
import Run.M126P15
import Run.M127P00
import Run.M127P01
import Run.M127P02
import Run.M127P03
import Run.M127P04
import Run.M127P05
import Run.M127P06
import Run.M127P07
import Run.M127P08
import Run.M127P09
import Run.M127P10
import Run.M127P11
import Run.M127P12
import Run.M127P13
import Run.M127P14
import Run.M127P15
import Run.M128P00
import Run.M128P01
import Run.M128P02
import Run.M128P03
import Run.M128P04
import Run.M128P05
import Run.M128P06
import Run.M128P07
import Run.M128P08
import Run.M128P09
import Run.M128P10
import Run.M128P11
import Run.M128P12
import Run.M128P13
import Run.M128P14
import Run.M128P15
import Run.M129P00
import Run.M129P01
import Run.M129P02
import Run.M129P03
import Run.M129P04
import Run.M129P05
import Run.M129P06
import Run.M129P07
import Run.M129P08
import Run.M129P09
import Run.M129P10
import Run.M129P11
import Run.M129P12
import Run.M129P13
import Run.M129P14
import Run.M129P15

namespace CheckCore.Run

/-- How many parts the `a`-range of `m` is split into. -/
def partsOf (m : Nat) : Nat := if 126 ≤ m then 16 else if 122 ≤ m then 8 else if 118 ≤ m then 4 else 1

theorem all_1 : ∀ r < 1, checkPart 1 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_1_0
theorem all_2 : ∀ r < 1, checkPart 2 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_2_0
theorem all_3 : ∀ r < 1, checkPart 3 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_3_0
theorem all_4 : ∀ r < 1, checkPart 4 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_4_0
theorem all_5 : ∀ r < 1, checkPart 5 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_5_0
theorem all_6 : ∀ r < 1, checkPart 6 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_6_0
theorem all_7 : ∀ r < 1, checkPart 7 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_7_0
theorem all_8 : ∀ r < 1, checkPart 8 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_8_0
theorem all_9 : ∀ r < 1, checkPart 9 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_9_0
theorem all_10 : ∀ r < 1, checkPart 10 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_10_0
theorem all_11 : ∀ r < 1, checkPart 11 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_11_0
theorem all_12 : ∀ r < 1, checkPart 12 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_12_0
theorem all_13 : ∀ r < 1, checkPart 13 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_13_0
theorem all_14 : ∀ r < 1, checkPart 14 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_14_0
theorem all_15 : ∀ r < 1, checkPart 15 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_15_0
theorem all_16 : ∀ r < 1, checkPart 16 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_16_0
theorem all_17 : ∀ r < 1, checkPart 17 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_17_0
theorem all_18 : ∀ r < 1, checkPart 18 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_18_0
theorem all_19 : ∀ r < 1, checkPart 19 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_19_0
theorem all_20 : ∀ r < 1, checkPart 20 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_20_0
theorem all_21 : ∀ r < 1, checkPart 21 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_21_0
theorem all_22 : ∀ r < 1, checkPart 22 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_22_0
theorem all_23 : ∀ r < 1, checkPart 23 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_23_0
theorem all_24 : ∀ r < 1, checkPart 24 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_24_0
theorem all_25 : ∀ r < 1, checkPart 25 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_25_0
theorem all_26 : ∀ r < 1, checkPart 26 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_26_0
theorem all_27 : ∀ r < 1, checkPart 27 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_27_0
theorem all_28 : ∀ r < 1, checkPart 28 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_28_0
theorem all_29 : ∀ r < 1, checkPart 29 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_29_0
theorem all_30 : ∀ r < 1, checkPart 30 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_30_0
theorem all_31 : ∀ r < 1, checkPart 31 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_31_0
theorem all_32 : ∀ r < 1, checkPart 32 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_32_0
theorem all_33 : ∀ r < 1, checkPart 33 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_33_0
theorem all_34 : ∀ r < 1, checkPart 34 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_34_0
theorem all_35 : ∀ r < 1, checkPart 35 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_35_0
theorem all_36 : ∀ r < 1, checkPart 36 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_36_0
theorem all_37 : ∀ r < 1, checkPart 37 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_37_0
theorem all_38 : ∀ r < 1, checkPart 38 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_38_0
theorem all_39 : ∀ r < 1, checkPart 39 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_39_0
theorem all_40 : ∀ r < 1, checkPart 40 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_40_0
theorem all_41 : ∀ r < 1, checkPart 41 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_41_0
theorem all_42 : ∀ r < 1, checkPart 42 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_42_0
theorem all_43 : ∀ r < 1, checkPart 43 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_43_0
theorem all_44 : ∀ r < 1, checkPart 44 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_44_0
theorem all_45 : ∀ r < 1, checkPart 45 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_45_0
theorem all_46 : ∀ r < 1, checkPart 46 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_46_0
theorem all_47 : ∀ r < 1, checkPart 47 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_47_0
theorem all_48 : ∀ r < 1, checkPart 48 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_48_0
theorem all_49 : ∀ r < 1, checkPart 49 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_49_0
theorem all_50 : ∀ r < 1, checkPart 50 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_50_0
theorem all_51 : ∀ r < 1, checkPart 51 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_51_0
theorem all_52 : ∀ r < 1, checkPart 52 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_52_0
theorem all_53 : ∀ r < 1, checkPart 53 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_53_0
theorem all_54 : ∀ r < 1, checkPart 54 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_54_0
theorem all_55 : ∀ r < 1, checkPart 55 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_55_0
theorem all_56 : ∀ r < 1, checkPart 56 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_56_0
theorem all_57 : ∀ r < 1, checkPart 57 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_57_0
theorem all_58 : ∀ r < 1, checkPart 58 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_58_0
theorem all_59 : ∀ r < 1, checkPart 59 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_59_0
theorem all_60 : ∀ r < 1, checkPart 60 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_60_0
theorem all_61 : ∀ r < 1, checkPart 61 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_61_0
theorem all_62 : ∀ r < 1, checkPart 62 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_62_0
theorem all_63 : ∀ r < 1, checkPart 63 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_63_0
theorem all_64 : ∀ r < 1, checkPart 64 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_64_0
theorem all_65 : ∀ r < 1, checkPart 65 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_65_0
theorem all_66 : ∀ r < 1, checkPart 66 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_66_0
theorem all_67 : ∀ r < 1, checkPart 67 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_67_0
theorem all_68 : ∀ r < 1, checkPart 68 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_68_0
theorem all_69 : ∀ r < 1, checkPart 69 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_69_0
theorem all_70 : ∀ r < 1, checkPart 70 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_70_0
theorem all_71 : ∀ r < 1, checkPart 71 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_71_0
theorem all_72 : ∀ r < 1, checkPart 72 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_72_0
theorem all_73 : ∀ r < 1, checkPart 73 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_73_0
theorem all_74 : ∀ r < 1, checkPart 74 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_74_0
theorem all_75 : ∀ r < 1, checkPart 75 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_75_0
theorem all_76 : ∀ r < 1, checkPart 76 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_76_0
theorem all_77 : ∀ r < 1, checkPart 77 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_77_0
theorem all_78 : ∀ r < 1, checkPart 78 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_78_0
theorem all_79 : ∀ r < 1, checkPart 79 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_79_0
theorem all_80 : ∀ r < 1, checkPart 80 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_80_0
theorem all_81 : ∀ r < 1, checkPart 81 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_81_0
theorem all_82 : ∀ r < 1, checkPart 82 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_82_0
theorem all_83 : ∀ r < 1, checkPart 83 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_83_0
theorem all_84 : ∀ r < 1, checkPart 84 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_84_0
theorem all_85 : ∀ r < 1, checkPart 85 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_85_0
theorem all_86 : ∀ r < 1, checkPart 86 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_86_0
theorem all_87 : ∀ r < 1, checkPart 87 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_87_0
theorem all_88 : ∀ r < 1, checkPart 88 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_88_0
theorem all_89 : ∀ r < 1, checkPart 89 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_89_0
theorem all_90 : ∀ r < 1, checkPart 90 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_90_0
theorem all_91 : ∀ r < 1, checkPart 91 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_91_0
theorem all_92 : ∀ r < 1, checkPart 92 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_92_0
theorem all_93 : ∀ r < 1, checkPart 93 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_93_0
theorem all_94 : ∀ r < 1, checkPart 94 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_94_0
theorem all_95 : ∀ r < 1, checkPart 95 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_95_0
theorem all_96 : ∀ r < 1, checkPart 96 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_96_0
theorem all_97 : ∀ r < 1, checkPart 97 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_97_0
theorem all_98 : ∀ r < 1, checkPart 98 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_98_0
theorem all_99 : ∀ r < 1, checkPart 99 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_99_0
theorem all_100 : ∀ r < 1, checkPart 100 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_100_0
theorem all_101 : ∀ r < 1, checkPart 101 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_101_0
theorem all_102 : ∀ r < 1, checkPart 102 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_102_0
theorem all_103 : ∀ r < 1, checkPart 103 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_103_0
theorem all_104 : ∀ r < 1, checkPart 104 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_104_0
theorem all_105 : ∀ r < 1, checkPart 105 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_105_0
theorem all_106 : ∀ r < 1, checkPart 106 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_106_0
theorem all_107 : ∀ r < 1, checkPart 107 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_107_0
theorem all_108 : ∀ r < 1, checkPart 108 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_108_0
theorem all_109 : ∀ r < 1, checkPart 109 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_109_0
theorem all_110 : ∀ r < 1, checkPart 110 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_110_0
theorem all_111 : ∀ r < 1, checkPart 111 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_111_0
theorem all_112 : ∀ r < 1, checkPart 112 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_112_0
theorem all_113 : ∀ r < 1, checkPart 113 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_113_0
theorem all_114 : ∀ r < 1, checkPart 114 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_114_0
theorem all_115 : ∀ r < 1, checkPart 115 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_115_0
theorem all_116 : ∀ r < 1, checkPart 116 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_116_0
theorem all_117 : ∀ r < 1, checkPart 117 1 r = true := by
  intro r hr
  obtain rfl : r = 0 := by omega
  exact ok_117_0
theorem all_118 : ∀ r < 4, checkPart 118 4 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_118_0, ok_118_1, ok_118_2, ok_118_3]
theorem all_119 : ∀ r < 4, checkPart 119 4 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_119_0, ok_119_1, ok_119_2, ok_119_3]
theorem all_120 : ∀ r < 4, checkPart 120 4 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_120_0, ok_120_1, ok_120_2, ok_120_3]
theorem all_121 : ∀ r < 4, checkPart 121 4 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_121_0, ok_121_1, ok_121_2, ok_121_3]
theorem all_122 : ∀ r < 8, checkPart 122 8 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_122_0, ok_122_1, ok_122_2, ok_122_3, ok_122_4, ok_122_5, ok_122_6, ok_122_7]
theorem all_123 : ∀ r < 8, checkPart 123 8 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_123_0, ok_123_1, ok_123_2, ok_123_3, ok_123_4, ok_123_5, ok_123_6, ok_123_7]
theorem all_124 : ∀ r < 8, checkPart 124 8 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_124_0, ok_124_1, ok_124_2, ok_124_3, ok_124_4, ok_124_5, ok_124_6, ok_124_7]
theorem all_125 : ∀ r < 8, checkPart 125 8 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_125_0, ok_125_1, ok_125_2, ok_125_3, ok_125_4, ok_125_5, ok_125_6, ok_125_7]
theorem all_126 : ∀ r < 16, checkPart 126 16 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_126_0, ok_126_1, ok_126_2, ok_126_3, ok_126_4, ok_126_5, ok_126_6, ok_126_7, ok_126_8, ok_126_9, ok_126_10, ok_126_11, ok_126_12, ok_126_13, ok_126_14, ok_126_15]
theorem all_127 : ∀ r < 16, checkPart 127 16 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_127_0, ok_127_1, ok_127_2, ok_127_3, ok_127_4, ok_127_5, ok_127_6, ok_127_7, ok_127_8, ok_127_9, ok_127_10, ok_127_11, ok_127_12, ok_127_13, ok_127_14, ok_127_15]
theorem all_128 : ∀ r < 16, checkPart 128 16 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_128_0, ok_128_1, ok_128_2, ok_128_3, ok_128_4, ok_128_5, ok_128_6, ok_128_7, ok_128_8, ok_128_9, ok_128_10, ok_128_11, ok_128_12, ok_128_13, ok_128_14, ok_128_15]
theorem all_129 : ∀ r < 16, checkPart 129 16 r = true := by
  intro r hr
  interval_cases r
  exacts [ok_129_0, ok_129_1, ok_129_2, ok_129_3, ok_129_4, ok_129_5, ok_129_6, ok_129_7, ok_129_8, ok_129_9, ok_129_10, ok_129_11, ok_129_12, ok_129_13, ok_129_14, ok_129_15]

/-- Every part of every `m ≤ 129` passes. -/
theorem all_runs : ∀ m, 1 ≤ m → m ≤ 129 → ∀ r < partsOf m, checkPart m (partsOf m) r = true := by
  intro m h1 h2
  interval_cases m
  exacts [all_1, all_2, all_3, all_4, all_5, all_6, all_7, all_8, all_9, all_10, all_11, all_12, all_13, all_14, all_15, all_16, all_17, all_18, all_19, all_20, all_21, all_22, all_23, all_24, all_25, all_26, all_27, all_28, all_29, all_30, all_31, all_32, all_33, all_34, all_35, all_36, all_37, all_38, all_39, all_40, all_41, all_42, all_43, all_44, all_45, all_46, all_47, all_48, all_49, all_50, all_51, all_52, all_53, all_54, all_55, all_56, all_57, all_58, all_59, all_60, all_61, all_62, all_63, all_64, all_65, all_66, all_67, all_68, all_69, all_70, all_71, all_72, all_73, all_74, all_75, all_76, all_77, all_78, all_79, all_80, all_81, all_82, all_83, all_84, all_85, all_86, all_87, all_88, all_89, all_90, all_91, all_92, all_93, all_94, all_95, all_96, all_97, all_98, all_99, all_100, all_101, all_102, all_103, all_104, all_105, all_106, all_107, all_108, all_109, all_110, all_111, all_112, all_113, all_114, all_115, all_116, all_117, all_118, all_119, all_120, all_121, all_122, all_123, all_124, all_125, all_126, all_127, all_128, all_129]

end CheckCore.Run
