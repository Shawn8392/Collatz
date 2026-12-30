import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_12 : CheckCore.checkPart 127 16 12 = true := by native_decide
