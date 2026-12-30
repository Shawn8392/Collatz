import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_11 : CheckCore.checkPart 127 16 11 = true := by native_decide
