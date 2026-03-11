import React, { useState } from 'react';

const InputForm = ({ onResult }) => {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    age: '',
    gender: 'Male',
    symptoms: '',
    vitals: {
      bp_sys: '',
      bp_dia: '',
      hr: '',
      temp: '',
      spo2: ''
    },
    current_medications: '',
    lab_values: '',
    patient_history: '',
    family_history: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name.includes('.')) {
      const [parent, child] = name.split('.');
      setFormData(prev => ({
        ...prev,
        [parent]: { ...prev[parent], [child]: value }
      }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...formData,
          age: parseInt(formData.age),
          vitals: {
            BP: `${formData.vitals.bp_sys}/${formData.vitals.bp_dia}`,
            HR: formData.vitals.hr,
            Temp: formData.vitals.temp,
            SpO2: formData.vitals.spo2
          }
        })
      });
      const data = await response.json();
      onResult(data);
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to analyze patient. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="medical-card max-w-2xl mx-auto my-8">
      <h2 className="text-2xl font-bold text-blue-800 mb-6 flex items-center">
        <span className="mr-2">🩺</span> Patient Clinical Intake
      </h2>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700">Age</label>
            <input 
              type="number" name="age" required value={formData.age} onChange={handleChange}
              className="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 p-2 border"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Gender</label>
            <select 
              name="gender" value={formData.gender} onChange={handleChange}
              className="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 p-2 border"
            >
              <option>Male</option>
              <option>Female</option>
              <option>Other</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700">Symptoms</label>
          <textarea 
            name="symptoms" rows="3" required value={formData.symptoms} onChange={handleChange}
            placeholder="e.g., chest pain, shortness of breath, radiating to left arm"
            className="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 p-2 border"
          ></textarea>
        </div>

        <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
          <h3 className="text-sm font-semibold text-slate-600 mb-3 uppercase tracking-wider">Vitals</h3>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="text-xs text-slate-500">BP (Systolic)</label>
              <input type="text" name="vitals.bp_sys" placeholder="120" value={formData.vitals.bp_sys} onChange={handleChange} className="w-full p-2 border rounded" />
            </div>
            <div>
              <label className="text-xs text-slate-500">BP (Diastolic)</label>
              <input type="text" name="vitals.bp_dia" placeholder="80" value={formData.vitals.bp_dia} onChange={handleChange} className="w-full p-2 border rounded" />
            </div>
            <div>
              <label className="text-xs text-slate-500">HR (bpm)</label>
              <input type="text" name="vitals.hr" placeholder="72" value={formData.vitals.hr} onChange={handleChange} className="w-full p-2 border rounded" />
            </div>
            <div>
              <label className="text-xs text-slate-500">Temp (°C)</label>
              <input type="text" name="vitals.temp" placeholder="37.0" value={formData.vitals.temp} onChange={handleChange} className="w-full p-2 border rounded" />
            </div>
            <div>
              <label className="text-xs text-slate-500">SpO2 (%)</label>
              <input type="text" name="vitals.spo2" placeholder="98" value={formData.vitals.spo2} onChange={handleChange} className="w-full p-2 border rounded" />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700">Current Medications</label>
            <textarea name="current_medications" rows="2" value={formData.current_medications} onChange={handleChange} className="mt-1 block w-full border rounded p-2"></textarea>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Lab Values (Optional)</label>
            <textarea name="lab_values" rows="2" value={formData.lab_values} onChange={handleChange} placeholder="e.g. HbA1c: 7.2" className="mt-1 block w-full border rounded p-2"></textarea>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700">Patient & Family History</label>
          <div className="grid grid-cols-2 gap-4">
            <textarea name="patient_history" rows="2" value={formData.patient_history} onChange={handleChange} placeholder="Patient's medical history" className="mt-1 block w-full border rounded p-2"></textarea>
            <textarea name="family_history" rows="2" value={formData.family_history} onChange={handleChange} placeholder="Family medical history" className="mt-1 block w-full border rounded p-2"></textarea>
          </div>
        </div>

        <button 
          type="submit" disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-4 rounded-lg transition duration-200 flex justify-center items-center shadow-md disabled:bg-blue-300"
        >
          {loading ? (
            <>
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Analyzing Case...
            </>
          ) : "Analyze Patient Case"}
        </button>
      </form>
    </div>
  );
};

export default InputForm;
