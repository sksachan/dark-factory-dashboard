import { useState } from "react";

interface FormState {
  title: string;
  description: string;
  risk: "low" | "medium" | "high";
  out_of_scope: string;
}

interface Errors {
  title?: string;
  description?: string;
}

const INITIAL: FormState = {
  title: "",
  description: "",
  risk: "low",
  out_of_scope: "",
};

export default function IdeaForm() {
  const [form, setForm] = useState<FormState>(INITIAL);
  const [errors, setErrors] = useState<Errors>({});
  const [submitting, setSubmitting] = useState(false);
  const [successPath, setSuccessPath] = useState<string | null>(null);
  const [apiError, setApiError] = useState(false);

  const handleChange = (field: keyof FormState, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (field === "title" || field === "description") {
      setErrors((prev) => ({ ...prev, [field]: undefined }));
    }
  };

  const validate = (): boolean => {
    const next: Errors = {};
    if (!form.title.trim()) next.title = "Title is required";
    if (!form.description.trim()) next.description = "Description is required";
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSuccessPath(null);
    setApiError(false);
    if (!validate()) return;

    setSubmitting(true);
    try {
      const res = await fetch("/api/issues", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: form.title,
          description: form.description,
          risk: form.risk,
          out_of_scope: form.out_of_scope,
        }),
      });
      if (res.status === 201) {
        const data = await res.json();
        setSuccessPath(data.file_path);
        setForm(INITIAL);
      } else {
        setApiError(true);
      }
    } catch {
      setApiError(true);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form className="idea-form" onSubmit={handleSubmit} noValidate>
      <h2>Submit Idea</h2>

      <div className="form-group">
        <label htmlFor="title">Title *</label>
        <input
          id="title"
          type="text"
          className={errors.title ? "error" : ""}
          value={form.title}
          onChange={(e) => handleChange("title", e.target.value)}
        />
        {errors.title && <p className="field-error">{errors.title}</p>}
      </div>

      <div className="form-group">
        <label htmlFor="description">Description *</label>
        <textarea
          id="description"
          rows={4}
          className={errors.description ? "error" : ""}
          value={form.description}
          onChange={(e) => handleChange("description", e.target.value)}
        />
        {errors.description && (
          <p className="field-error">{errors.description}</p>
        )}
      </div>

      <div className="form-group">
        <label htmlFor="risk">Risk</label>
        <select
          id="risk"
          value={form.risk}
          onChange={(e) => handleChange("risk", e.target.value)}
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>

      <div className="form-group">
        <label htmlFor="out_of_scope">Out of Scope (optional)</label>
        <textarea
          id="out_of_scope"
          rows={3}
          value={form.out_of_scope}
          onChange={(e) => handleChange("out_of_scope", e.target.value)}
        />
      </div>

      <button type="submit" className="btn-submit" disabled={submitting}>
        {submitting ? "Submitting…" : "Submit"}
      </button>

      {successPath && (
        <div className="banner banner-success">
          Idea submitted! File: <code>{successPath}</code>
        </div>
      )}
      {apiError && (
        <div className="banner banner-error">
          Submission failed — please try again
        </div>
      )}
    </form>
  );
}
