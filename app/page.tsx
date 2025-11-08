"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Upload, FileText, CheckCircle, AlertTriangle, Sparkles } from "lucide-react"
import { ComplianceResults } from "@/components/compliance-results"

interface ComplianceResult {
  compliance_percentage: number
  compliant_points: string[]
  non_compliant_points: string[]
  missing_requirements: string[]
  recommendations: string[]
}

export default function ComplianceAnalyzer() {
  const [regulatoryFile, setRegulatoryFile] = useState<File | null>(null)
  const [companyFile, setCompanyFile] = useState<File | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [results, setResults] = useState<ComplianceResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFileUpload = (file: File, type: "regulatory" | "company") => {
    if (type === "regulatory") {
      setRegulatoryFile(file)
    } else {
      setCompanyFile(file)
    }
    setError(null)
    setResults(null)
  }

  const analyzeCompliance = async () => {
    if (!regulatoryFile || !companyFile) {
      setError("Please upload both documents before analyzing.")
      return
    }

    setIsAnalyzing(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append("regulatory_doc", regulatoryFile)
      formData.append("company_doc", companyFile)

      const response = await fetch("/api/analyze", {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`)
      }

      const result = await response.json()
      setResults(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred during analysis")
    } finally {
      setIsAnalyzing(false)
    }
  }

  const resetAnalysis = () => {
    setRegulatoryFile(null)
    setCompanyFile(null)
    setResults(null)
    setError(null)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 dark:from-gray-900 dark:via-blue-900/20 dark:to-indigo-900/30">
      <div className="container mx-auto px-4 py-12">
        <div className="text-center mb-12">
          <div className="flex items-center justify-center gap-3 mb-6">
            <Sparkles className="h-8 w-8 text-blue-600" />
            <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-600 bg-clip-text text-transparent">
              Document Compliance Analyzer
            </h1>
            <Sparkles className="h-8 w-8 text-purple-600" />
          </div>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto leading-relaxed">
            Upload your regulatory and company documents to get an AI-powered compliance analysis with detailed
            insights, downloadable reports, and actionable recommendations.
          </p>
        </div>

        <div className="max-w-5xl mx-auto space-y-8">
          {/* File Upload Section */}
          <div className="grid md:grid-cols-2 gap-8">
            <Card className="shadow-xl border-2 border-blue-200 dark:border-blue-800 hover:shadow-2xl transition-all duration-300">
              <CardHeader className="bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-900/30 dark:to-indigo-900/30">
                <CardTitle className="flex items-center gap-3 text-blue-700 dark:text-blue-300">
                  <FileText className="h-6 w-6" />
                  Regulatory Document
                </CardTitle>
                <CardDescription className="text-blue-600 dark:text-blue-400">
                  Upload the government regulation or standard document (PDF, DOCX, or TXT)
                </CardDescription>
              </CardHeader>
              <CardContent className="pt-6">
                <div className="space-y-4">
                  <div className="flex items-center justify-center w-full">
                    <label className="flex flex-col items-center justify-center w-full h-40 border-3 border-blue-300 border-dashed rounded-2xl cursor-pointer bg-blue-50/50 dark:hover:bg-blue-900/20 dark:bg-blue-900/10 hover:bg-blue-100 dark:border-blue-600 dark:hover:border-blue-500 transition-all duration-300">
                      <div className="flex flex-col items-center justify-center pt-5 pb-6">
                        <Upload className="w-10 h-10 mb-4 text-blue-500 dark:text-blue-400" />
                        <p className="mb-2 text-base font-semibold text-blue-600 dark:text-blue-400">
                          Click to upload or drag and drop
                        </p>
                        <p className="text-sm text-blue-500 dark:text-blue-400">PDF, DOCX, or TXT files</p>
                      </div>
                      <Input
                        type="file"
                        className="hidden"
                        accept=".pdf,.docx,.txt"
                        onChange={(e) => {
                          const file = e.target.files?.[0]
                          if (file) handleFileUpload(file, "regulatory")
                        }}
                      />
                    </label>
                  </div>
                  {regulatoryFile && (
                    <div className="flex items-center gap-3 p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl border border-emerald-200 dark:border-emerald-800">
                      <CheckCircle className="h-5 w-5 text-emerald-600" />
                      <span className="text-sm font-medium text-emerald-700 dark:text-emerald-400">
                        {regulatoryFile.name}
                      </span>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            <Card className="shadow-xl border-2 border-emerald-200 dark:border-emerald-800 hover:shadow-2xl transition-all duration-300">
              <CardHeader className="bg-gradient-to-r from-emerald-50 to-green-50 dark:from-emerald-900/30 dark:to-green-900/30">
                <CardTitle className="flex items-center gap-3 text-emerald-700 dark:text-emerald-300">
                  <FileText className="h-6 w-6" />
                  Company Document
                </CardTitle>
                <CardDescription className="text-emerald-600 dark:text-emerald-400">
                  Upload your company's compliance or policy document (PDF, DOCX, or TXT)
                </CardDescription>
              </CardHeader>
              <CardContent className="pt-6">
                <div className="space-y-4">
                  <div className="flex items-center justify-center w-full">
                    <label className="flex flex-col items-center justify-center w-full h-40 border-3 border-emerald-300 border-dashed rounded-2xl cursor-pointer bg-emerald-50/50 dark:hover:bg-emerald-900/20 dark:bg-emerald-900/10 hover:bg-emerald-100 dark:border-emerald-600 dark:hover:border-emerald-500 transition-all duration-300">
                      <div className="flex flex-col items-center justify-center pt-5 pb-6">
                        <Upload className="w-10 h-10 mb-4 text-emerald-500 dark:text-emerald-400" />
                        <p className="mb-2 text-base font-semibold text-emerald-600 dark:text-emerald-400">
                          Click to upload or drag and drop
                        </p>
                        <p className="text-sm text-emerald-500 dark:text-emerald-400">PDF, DOCX, or TXT files</p>
                      </div>
                      <Input
                        type="file"
                        className="hidden"
                        accept=".pdf,.docx,.txt"
                        onChange={(e) => {
                          const file = e.target.files?.[0]
                          if (file) handleFileUpload(file, "company")
                        }}
                      />
                    </label>
                  </div>
                  {companyFile && (
                    <div className="flex items-center gap-3 p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-xl border border-emerald-200 dark:border-emerald-800">
                      <CheckCircle className="h-5 w-5 text-emerald-600" />
                      <span className="text-sm font-medium text-emerald-700 dark:text-emerald-400">
                        {companyFile.name}
                      </span>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Analysis Button */}
          <div className="text-center">
            <Button
              onClick={analyzeCompliance}
              disabled={!regulatoryFile || !companyFile || isAnalyzing}
              size="lg"
              className="px-12 py-4 text-lg font-semibold bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-xl hover:shadow-2xl transition-all duration-300"
            >
              {isAnalyzing ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-3" />
                  Analyzing Documents...
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5 mr-2" />
                  Analyze Compliance
                </>
              )}
            </Button>
          </div>

          {/* Error Display */}
          {error && (
            <Alert variant="destructive" className="border-2 border-rose-200 bg-rose-50 dark:bg-rose-900/20">
              <AlertTriangle className="h-5 w-5" />
              <AlertDescription className="text-base font-medium">{error}</AlertDescription>
            </Alert>
          )}

          {/* Results Section */}
          {results && <ComplianceResults results={results} onReset={resetAnalysis} />}
        </div>
      </div>
    </div>
  )
}
