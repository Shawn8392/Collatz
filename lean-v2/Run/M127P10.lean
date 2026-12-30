import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_10 : CheckCore.checkPart 127 16 10 = true := by native_decide
