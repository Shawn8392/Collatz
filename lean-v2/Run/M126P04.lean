import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_4 : CheckCore.checkPart 126 16 4 = true := by native_decide
