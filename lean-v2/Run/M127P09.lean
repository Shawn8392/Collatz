import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_9 : CheckCore.checkPart 127 16 9 = true := by native_decide
