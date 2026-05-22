import Link from "next/link";
import { ArrowRight, Brain, Lock, Zap, BarChart3, FileText, Target } from "lucide-react";

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-950 to-slate-900 text-white">
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-5 max-w-7xl mx-auto">
        <div className="flex items-center gap-2 font-bold text-xl">
          <Brain className="w-6 h-6 text-blue-400" />
          Resume Intelligence
        </div>
        <div className="flex items-center gap-4">
          <Link href="/login" className="text-slate-300 hover:text-white transition-colors">
            Sign in
          </Link>
          <Link
            href="/register"
            className="bg-blue-600 hover:bg-blue-500 px-4 py-2 rounded-lg font-medium transition-colors"
          >
            Get started
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="text-center px-8 py-24 max-w-4xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-blue-900/40 border border-blue-700/50 rounded-full px-4 py-1.5 text-sm text-blue-300 mb-8">
          <Lock className="w-3.5 h-3.5" />
          100% private — AI runs locally on your machine
        </div>
        <h1 className="text-5xl md:text-6xl font-bold leading-tight mb-6">
          Land your dream job with{" "}
          <span className="text-blue-400">AI-powered</span> resume analysis
        </h1>
        <p className="text-xl text-slate-300 mb-10 max-w-2xl mx-auto">
          Upload your resume, paste a job description, and get an instant ATS compatibility
          score with actionable recommendations — all without sending your data to third-party APIs.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link
            href="/register"
            className="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-500 px-8 py-3.5 rounded-xl font-semibold text-lg transition-colors"
          >
            Analyze my resume <ArrowRight className="w-5 h-5" />
          </Link>
          <Link
            href="https://github.com/your-org/ai-resume-platform"
            className="flex items-center justify-center gap-2 border border-slate-600 hover:border-slate-400 px-8 py-3.5 rounded-xl font-semibold text-lg transition-colors"
            target="_blank"
          >
            View on GitHub
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="px-8 py-16 max-w-7xl mx-auto">
        <h2 className="text-3xl font-bold text-center mb-12">Everything you need to get hired</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {[
            {
              icon: <FileText className="w-6 h-6 text-blue-400" />,
              title: "Smart Resume Parsing",
              desc: "Upload PDF or DOCX — we extract skills, experience, education, and projects into structured data.",
            },
            {
              icon: <Target className="w-6 h-6 text-green-400" />,
              title: "ATS Compatibility Score",
              desc: "6-dimension scoring: keyword coverage, skill alignment, experience fit, and more.",
            },
            {
              icon: <Zap className="w-6 h-6 text-yellow-400" />,
              title: "AI Optimization",
              desc: "Bullet point enhancer, keyword injector, cover letter generator, and interview prep.",
            },
            {
              icon: <BarChart3 className="w-6 h-6 text-purple-400" />,
              title: "Score Dashboard",
              desc: "Visual breakdown of every scoring dimension with specific improvement recommendations.",
            },
            {
              icon: <Brain className="w-6 h-6 text-pink-400" />,
              title: "Local LLM via Ollama",
              desc: "All AI inference runs on your machine. Your resume never leaves your infrastructure.",
            },
            {
              icon: <Lock className="w-6 h-6 text-red-400" />,
              title: "Privacy First",
              desc: "No third-party AI APIs. No data collection. Open source and self-hostable.",
            },
          ].map((f) => (
            <div
              key={f.title}
              className="bg-slate-800/50 border border-slate-700/50 rounded-xl p-6 hover:border-slate-600 transition-colors"
            >
              <div className="mb-3">{f.icon}</div>
              <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
              <p className="text-slate-400 text-sm leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="text-center py-12 text-slate-500 text-sm border-t border-slate-800">
        <p>Built with ❤️ for job seekers everywhere · MIT License</p>
      </footer>
    </main>
  );
}
