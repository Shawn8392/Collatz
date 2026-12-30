import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_7 : CheckCore.checkPart 127 16 7 = true := by native_decide
