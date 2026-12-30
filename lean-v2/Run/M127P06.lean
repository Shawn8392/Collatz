import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_6 : CheckCore.checkPart 127 16 6 = true := by native_decide
