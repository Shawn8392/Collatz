import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_2 : CheckCore.checkPart 127 16 2 = true := by native_decide
