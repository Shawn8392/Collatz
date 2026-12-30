import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_96_0 : CheckCore.checkPart 96 1 0 = true := by native_decide
