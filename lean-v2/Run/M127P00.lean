import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_0 : CheckCore.checkPart 127 16 0 = true := by native_decide
