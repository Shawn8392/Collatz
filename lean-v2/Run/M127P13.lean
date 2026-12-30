import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_13 : CheckCore.checkPart 127 16 13 = true := by native_decide
