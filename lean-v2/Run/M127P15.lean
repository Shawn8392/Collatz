import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_15 : CheckCore.checkPart 127 16 15 = true := by native_decide
