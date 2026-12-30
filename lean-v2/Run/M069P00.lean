import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_69_0 : CheckCore.checkPart 69 1 0 = true := by native_decide
