// Auto-fermeture des alertes Bootstrap
document.addEventListener('DOMContentLoaded', function () {
  setTimeout(function () {
    document.querySelectorAll('.alert:not(.alert-danger)').forEach(function (el) {
      let alert = bootstrap.Alert.getOrCreateInstance(el);
      alert.close();
    });
  }, 4000);
});