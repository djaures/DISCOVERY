"""
Serveur Flask pour la simulation FOTA avec visualisation 3D
Inclut: FOTA, Features On-Demand, Maintenance Prédictive, Dashboard Admin
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import time
import sys
import os
from datetime import datetime, timedelta

# Importer la classe Vehicle
sys.path.insert(0, os.path.dirname(__file__))
try:
    from vehicle import Vehicle
except ImportError:
    # Fallback simple si vehicle.py a des problèmes
    class Vehicle:
        def __init__(self, vin):
            self.vin = vin
            self.firmware_version = "1.0.0"
            self.state = "A_L_ARRET"
            self.features = []

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Initialisation du véhicule
vehicle = Vehicle("VF123456789")

# État de simulation
simulation_state = {
    "progress": 0,
    "updating": False,
    "status_message": "Prêt",
    "firmware_version": "1.0.5",
    "vehicle_position": {"x": 0, "y": 0, "z": 0},
    "vehicle_rotation": {"x": 0, "y": 0, "z": 0}
}

# ==================== UTILITAIRES ====================
def load_json(filepath):
    """Charge un fichier JSON"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

def save_json(filepath, data):
    """Sauvegarde un fichier JSON"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def log_audit(event_type, description, details=None):
    """Enregistre un événement d'audit"""
    security_logs = load_json('security_logs.json')
    
    log_entry = {
        "timestamp": datetime.now().isoformat() + 'Z',
        "event_type": event_type,
        "description": description,
        "status": "success",
        "details": details or {}
    }
    
    security_logs.get('audit_logs', []).append(log_entry)
    save_json('security_logs.json', security_logs)

def calculate_maintenance_alerts():
    """Calcule les alertes de maintenance prédictive"""
    telemetry = load_json('vehicle_telemetry.json')
    alerts = []
    
    # Alertes basées sur les seuils
    if telemetry['telemetry']['battery_health'] < 80:
        alerts.append({
            'id': 'battery_low',
            'icon': '🔋',
            'title': 'Batterie dégradée',
            'severity': 'warning',
            'message': f"Santé batterie: {telemetry['telemetry']['battery_health']}%"
        })
    
    if telemetry['telemetry']['tire_wear_percentage'] > 30:
        alerts.append({
            'id': 'tire_wear',
            'icon': '⚠️',
            'title': 'Usure pneus élevée',
            'severity': 'warning',
            'message': f"Usure: {telemetry['telemetry']['tire_wear_percentage']}%"
        })
    
    if telemetry['telemetry']['brake_pad_wear'] > 50:
        alerts.append({
            'id': 'brake_pads',
            'icon': '⚠️',
            'title': 'Plaquettes de frein usées',
            'severity': 'warning',
            'message': f"Usure: {telemetry['telemetry']['brake_pad_wear']}%"
        })
    
    # Maintenance planifiée
    mileage = telemetry['telemetry']['mileage_km']
    for service in telemetry['maintenance_schedule']:
        due_km = service['due_at_km']
        if mileage >= due_km * 0.8:  # Alerte à 80% du kilométrage
            alerts.append({
                'id': service['type'],
                'icon': '🔧',
                'title': service['description'],
                'severity': service['severity'],
                'message': f"Dû à {service['due_at_km']}km (actuellement {mileage}km)"
            })
    
    return alerts



# ==================== ROUTES PRINCIPALES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/driver')
def driver_dashboard():
    return render_template('driver.html')

@app.route('/admin')
def admin_dashboard():
    return render_template('admin.html')

# ==================== API VÉHICULE ====================

@app.route('/api/vehicle-status')
def get_vehicle_status():
    """Retourne l'état complet du véhicule"""
    telemetry = load_json('vehicle_telemetry.json')
    features = load_json('features_db.json')
    
    return jsonify({
        "vin": vehicle.vin,
        "firmware": simulation_state["firmware_version"],
        "state": vehicle.state,
        "telemetry": telemetry['telemetry'],
        "maintenance_alerts": calculate_maintenance_alerts(),
        "features_count": len([f for f in features['features'] if f['enabled']]),
        "battery_health": telemetry['telemetry']['battery_health'],
        "mileage": telemetry['telemetry']['mileage_km']
    })

# ==================== API FEATURES ON-DEMAND ====================

@app.route('/api/features')
def get_features():
    """Retourne toutes les features disponibles"""
    features = load_json('features_db.json')
    return jsonify(features)

@app.route('/api/features/<feature_id>/activate', methods=['POST'])
def activate_feature(feature_id):
    """Active une feature (abonnement ou permanent)"""
    data = request.get_json()
    payment_type = data.get('payment_type')  # 'monthly' ou 'permanent'
    
    features = load_json('features_db.json')
    
    for feature in features['features']:
        if feature['id'] == feature_id:
            feature['enabled'] = True
            feature['subscription'] = payment_type
            feature['activation_date'] = datetime.now().isoformat() + 'Z'
            
            save_json('features_db.json', features)
            log_audit('feature_activated', f"Feature {feature_id} activated ({payment_type})", 
                     {'feature_id': feature_id, 'payment_type': payment_type})
            
            return jsonify({
                'success': True,
                'message': f"Feature {feature['name']} activée!",
                'feature': feature
            })
    
    return jsonify({'error': 'Feature not found'}), 404

@app.route('/api/features/<feature_id>/deactivate', methods=['POST'])
def deactivate_feature(feature_id):
    """Désactive une feature"""
    features = load_json('features_db.json')
    
    for feature in features['features']:
        if feature['id'] == feature_id:
            feature['enabled'] = False
            feature['subscription'] = None
            
            save_json('features_db.json', features)
            log_audit('feature_deactivated', f"Feature {feature_id} deactivated", 
                     {'feature_id': feature_id})
            
            return jsonify({
                'success': True,
                'message': f"Feature {feature['name']} désactivée"
            })
    
    return jsonify({'error': 'Feature not found'}), 404

# ==================== API MAINTENANCE & TÉLÉMÉTRIE ====================

@app.route('/api/telemetry')
def get_telemetry():
    """Retourne la télémétrie complète du véhicule"""
    telemetry = load_json('vehicle_telemetry.json')
    return jsonify(telemetry)

@app.route('/api/maintenance-alerts')
def get_maintenance_alerts():
    """Retourne les alertes de maintenance prédictive"""
    alerts = calculate_maintenance_alerts()
    return jsonify({'alerts': alerts})

@app.route('/api/telemetry/update', methods=['POST'])
def update_telemetry():
    """Met à jour la télémétrie du véhicule (simulation)"""
    data = request.get_json()
    telemetry = load_json('vehicle_telemetry.json')
    
    # Mise à jour des valeurs
    if 'mileage_km' in data:
        telemetry['telemetry']['mileage_km'] += data['mileage_km']
    if 'battery_percentage' in data:
        telemetry['telemetry']['battery_percentage'] = min(100, data['battery_percentage'])
    
    telemetry['telemetry']['last_update'] = datetime.now().isoformat() + 'Z'
    save_json('vehicle_telemetry.json', telemetry)
    
    return jsonify({'success': True, 'telemetry': telemetry['telemetry']})

# ==================== API FOTA ====================

@app.route('/api/start-update', methods=['POST'])
def start_update():
    """Démarrer une mise à jour FOTA"""
    global simulation_state
    
    if simulation_state["updating"]:
        return jsonify({"error": "Mise à jour déjà en cours"}), 400
    
    simulation_state["updating"] = True
    simulation_state["progress"] = 0
    simulation_state["status_message"] = "Téléchargement..."
    
    log_audit('fota_started', 'FOTA update initiated', 
             {'target_version': '1.0.5'})
    
    return jsonify({"success": True})

@app.route('/api/update-progress', methods=['POST'])
def update_progress():
    """Mettre à jour la progression FOTA"""
    data = request.get_json()
    simulation_state["progress"] = data.get("progress", 0)
    simulation_state["status_message"] = data.get("message", "")
    
    if simulation_state["progress"] >= 100:
        simulation_state["updating"] = False
        simulation_state["status_message"] = "Mise à jour complétée !"
        simulation_state["firmware_version"] = "1.0.5"
        
        log_audit('fota_completed', 'FOTA update completed successfully', 
                 {'new_version': '1.0.5'})
    
    return jsonify({"success": True})

@app.route('/api/simulation-state')
def get_simulation_state():
    """Retourne l'état de la simulation"""
    return jsonify(simulation_state)

# ==================== API ADMIN & SÉCURITÉ ====================

@app.route('/api/admin/security-logs')
def get_security_logs():
    """Retourne les logs de sécurité"""
    security_logs = load_json('security_logs.json')
    return jsonify(security_logs)

@app.route('/api/admin/audit-trail')
def get_audit_trail():
    """Retourne la piste d'audit complète"""
    security_logs = load_json('security_logs.json')
    return jsonify({'audit_logs': security_logs.get('audit_logs', [])})

@app.route('/api/admin/incidents')
def get_incidents():
    """Retourne les incidents enregistrés"""
    security_logs = load_json('security_logs.json')
    return jsonify({'incidents': security_logs.get('incidents', [])})

@app.route('/api/admin/fota-history')
def get_fota_history():
    """Retourne l'historique des mises à jour FOTA"""
    security_logs = load_json('security_logs.json')
    return jsonify({'fota_history': security_logs.get('fota_history', [])})

@app.route('/api/admin/vehicle-metrics')
def get_vehicle_metrics():
    """Retourne les métriques du véhicule pour l'admin"""
    telemetry = load_json('vehicle_telemetry.json')
    features = load_json('features_db.json')
    security_logs = load_json('security_logs.json')
    
    enabled_features = [f for f in features['features'] if f['enabled']]
    revenue = sum([f['price_monthly'] if f['subscription'] == 'monthly' 
                   else f['price_permanent'] if f['subscription'] == 'permanent' else 0 
                   for f in enabled_features])
    
    return jsonify({
        'mileage': telemetry['telemetry']['mileage_km'],
        'battery_health': telemetry['telemetry']['battery_health'],
        'features_enabled': len(enabled_features),
        'monthly_revenue': revenue,
        'fota_count': len(security_logs.get('fota_history', [])),
        'incidents_open': len([i for i in security_logs.get('incidents', []) if not i.get('resolved', False)]),
        'last_update': telemetry['telemetry']['last_update']
    })

@app.route('/api/admin/rollback', methods=['POST'])
def rollback_firmware():
    """Effectuer un rollback firmware"""
    data = request.get_json()
    target_version = data.get('version')
    
    security_logs = load_json('security_logs.json')
    
    # Chercher la version dans l'historique
    for version_info in security_logs.get('fota_history', []):
        if version_info['version'] == target_version:
            simulation_state["firmware_version"] = target_version
            log_audit('firmware_rollback', f'Rolled back to version {target_version}', 
                     {'target_version': target_version})
            
            return jsonify({
                'success': True,
                'message': f'Rollback à {target_version} réussi',
                'new_version': target_version
            })
    
    return jsonify({'error': 'Version not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5050)

