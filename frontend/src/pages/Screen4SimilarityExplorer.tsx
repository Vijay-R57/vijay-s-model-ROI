import React, { useEffect, useState } from 'react';
import { Search, Layers, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';
import type { MedicineInfo, SimilarMedicine } from '../api/client';

export const Screen4SimilarityExplorer: React.FC = () => {
  const [formData, setFormData] = useState<MedicineInfo>({
    medicine_name: 'SOROI RespiGuard 100mg',
    brand_name: 'SOROI RespiGuard',
    generic_name: 'Montelukast + Levocetirizine',
    therapeutic_area: 'Respiratory',
    indication: 'Asthma prophylaxis and allergic rhinitis management',
    target_specialty: 'Pulmonology, General Medicine',
    drug_class: 'Leukotriene Receptor Antagonist',
    dosage_form: 'Tablet',
    strength: '100 mg',
    medicine_category: 'SPECIALIZED'
  });

  const [similarMeds, setSimilarMeds] = useState<SimilarMedicine[]>([]);
  const [loading, setLoading] = useState(false);

  const handleCalculateSimilarity = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      const res = await api.calculateSimilarity(formData, 5, 0.40);
      setSimilarMeds(res.top_k_similar_medicines || []);
    } catch (err) {
      console.error('Error calculating similarity', err);
      setSimilarMeds([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleCalculateSimilarity();
  }, []);

  const topMatch = similarMeds.length > 0 ? similarMeds[0] : null;

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div style={{ marginBottom: '28px' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'var(--color-primary-light)', color: 'var(--color-primary-dark)', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', marginBottom: '8px' }}>
          CLINICAL NLP EMBEDDINGS
        </div>
        <h2 style={{ fontSize: '36px', fontWeight: 700, color: 'var(--color-navy)', letterSpacing: '-0.8px', margin: '0 0 6px 0', lineHeight: 1.15 }}>
          Similarity Engine Explorer
        </h2>
        <p style={{ color: 'var(--color-text-secondary)', fontSize: '15px', margin: 0 }}>
          Explore semantic matching and discover comparable portfolio drugs using 384-dimensional SentenceTransformer embeddings.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '24px', marginBottom: '24px' }}>
        {/* Medicine Input Form */}
        <form onSubmit={handleCalculateSimilarity} className="card-primary">
          <div className="param-group-title" style={{ marginBottom: '16px' }}>
            <Search size={16} color="var(--color-primary)" />
            <span>Query Medicine Clinical Attributes</span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <div>
              <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Medicine Brand Name</label>
              <input
                type="text"
                className="form-input"
                style={{ marginTop: '4px' }}
                value={formData.medicine_name}
                onChange={e => setFormData({ ...formData, medicine_name: e.target.value })}
                required
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Therapeutic Area</label>
                <select
                  className="form-select"
                  style={{ marginTop: '4px' }}
                  value={formData.therapeutic_area}
                  onChange={e => setFormData({ ...formData, therapeutic_area: e.target.value })}
                >
                  <option value="Cardiology">Cardiology</option>
                  <option value="Dermatology">Dermatology</option>
                  <option value="Diabetes">Diabetes</option>
                  <option value="ENT">ENT</option>
                  <option value="Gastroenterology">Gastroenterology</option>
                  <option value="General">General</option>
                  <option value="Nephrology">Nephrology</option>
                  <option value="Neurology">Neurology</option>
                  <option value="Oncology">Oncology</option>
                  <option value="Orthopedics">Orthopedics</option>
                  <option value="Pediatrics">Pediatrics</option>
                  <option value="Respiratory">Respiratory</option>
                  <option value="Urology">Urology</option>
                  <option value="Women's Health">Women's Health</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Drug Class</label>
                <input
                  type="text"
                  className="form-input"
                  style={{ marginTop: '4px' }}
                  value={formData.drug_class || ''}
                  onChange={e => setFormData({ ...formData, drug_class: e.target.value })}
                  placeholder="e.g. Leukotriene Antagonist"
                />
              </div>
            </div>

            <div>
              <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Target Specialties</label>
              <input
                type="text"
                className="form-input"
                style={{ marginTop: '4px' }}
                value={formData.target_specialty}
                onChange={e => setFormData({ ...formData, target_specialty: e.target.value })}
                placeholder="e.g. Pulmonology, General Medicine"
                required
              />
            </div>

            <div>
              <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Clinical Indication</label>
              <textarea
                className="form-input"
                style={{ marginTop: '4px', minHeight: '60px', resize: 'vertical' }}
                value={formData.indication}
                onChange={e => setFormData({ ...formData, indication: e.target.value })}
                required
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Dosage Form</label>
                <select
                  className="form-select"
                  style={{ marginTop: '4px' }}
                  value={formData.dosage_form}
                  onChange={e => setFormData({ ...formData, dosage_form: e.target.value })}
                >
                  <option value="Tablet">Tablet</option>
                  <option value="Capsule">Capsule</option>
                  <option value="Injection">Injection</option>
                  <option value="Syrup">Syrup</option>
                  <option value="Drops">Drops</option>
                  <option value="Cream">Cream</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '12px', color: 'var(--color-navy)', fontWeight: 600 }}>Strength</label>
                <input
                  type="text"
                  className="form-input"
                  style={{ marginTop: '4px' }}
                  value={formData.strength}
                  onChange={e => setFormData({ ...formData, strength: e.target.value })}
                  placeholder="e.g. 100 mg"
                />
              </div>
            </div>

            <button type="submit" className="btn-primary" disabled={loading} style={{ marginTop: '6px', justifyContent: 'center' }}>
              {loading ? 'Computing Embedding Matches...' : 'Find Comparable Medicines'}
            </button>
          </div>
        </form>

        {/* Model Architecture & Top Match Spotlight */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Top-Ranked Spotlight Card */}
          {topMatch && (
            <div className="card-insight">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span className="badge badge-validated">TOP SIMILARITY MATCH</span>
                <span style={{ fontSize: '18px', fontWeight: 700, color: 'var(--color-primary-dark)', fontFamily: 'var(--font-mono)' }}>
                  {(topMatch.similarity_score * 100).toFixed(1)}% Match
                </span>
              </div>
              <h3 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--color-navy)', margin: '0 0 6px 0' }}>
                {topMatch.similar_brand_name || topMatch.similar_medicine_name || topMatch.similar_medicine_id}
              </h3>
              <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)', margin: '0 0 12px 0' }}>
                Therapeutic Area: <strong>{topMatch.therapeutic_area}</strong> | Indication: {topMatch.indication || 'General management'}
              </p>
              
              <div style={{ background: '#FFFFFF', padding: '12px 14px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--color-primary-border)', fontSize: '12px', color: 'var(--color-navy)' }}>
                <strong>WHY THIS RECOMMENDATION?</strong> High cosine similarity overlap across therapeutic area, specialty coverage ({topMatch.target_specialty || 'General Medicine'}), and clinical indication.
              </div>
            </div>
          )}

          {/* Model Governance Architecture */}
          <div className="card-primary">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--color-primary-dark)', marginBottom: '8px' }}>
              <Layers size={18} />
              <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>SentenceTransformer Embedding Engine</h3>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)', lineHeight: 1.6, margin: '0 0 12px 0' }}>
              Encodes clinical metadata into 384-dimensional dense vector embeddings using <code>all-MiniLM-L6-v2</code>. It maps clinical indications, target medical specialties, and therapeutic drug classes directly to portfolio drugs with verified prescription history.
            </p>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--color-success)', fontSize: '12px', fontWeight: 600 }}>
              <ShieldCheck size={16} />
              <span>Threshold Filter: Cosine Similarity &ge; 40.0%</span>
            </div>
          </div>
        </div>
      </div>

      {/* Top Matching Portfolio Medicines Table */}
      <div className="card-primary">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--color-navy)', margin: 0 }}>
            Top Semantic Matches in Master Portfolio Catalog
          </h3>
          <span style={{ fontSize: '13px', color: 'var(--color-text-secondary)' }}>
            Found {similarMeds.length} comparable medicines
          </span>
        </div>

        {loading ? (
          <div style={{ padding: '36px', textAlign: 'center', color: 'var(--color-text-secondary)' }}>
            Generating SentenceTransformer embeddings and calculating cosine similarities...
          </div>
        ) : similarMeds.length === 0 ? (
          <div style={{ padding: '20px', color: 'var(--color-text-secondary)', fontSize: '14px' }}>
            No matching portfolio medicines found above the similarity threshold.
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table className="custom-table">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Medicine ID</th>
                  <th>Portfolio Brand Name</th>
                  <th>Therapeutic Area</th>
                  <th>Indication</th>
                  <th>Target Specialties</th>
                  <th>Similarity Match</th>
                </tr>
              </thead>
              <tbody>
                {similarMeds.map((med, index) => (
                  <tr key={index}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--color-text-muted)' }}>#{index + 1}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-primary-dark)', fontWeight: 600 }}>{med.similar_medicine_id}</td>
                    <td style={{ fontWeight: 600, color: 'var(--color-navy)' }}>{med.similar_brand_name || med.similar_medicine_name || med.similar_medicine_id}</td>
                    <td>
                      <span className="badge badge-validated">{med.therapeutic_area}</span>
                    </td>
                    <td style={{ fontSize: '13px', maxWidth: '280px', color: 'var(--color-text-secondary)' }}>{med.indication || 'General management'}</td>
                    <td style={{ fontSize: '13px' }}>{med.target_specialty || 'General Medicine'}</td>
                    <td>
                      <span className="badge badge-validated">
                        {(med.similarity_score * 100).toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
