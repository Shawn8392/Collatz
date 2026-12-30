import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_5 : CheckCore.checkPart 127 16 5 = true := by native_decide
