domain insurance;
scope { local(in requestContext, out responseContext) { runEndorsement; } }
application sppApp { environment testing { deploy insurance; } }
