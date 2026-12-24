// SPDX-FileCopyrightText: 2026 Genaro Aurelio Antonio Pacheco (Gaap72)
// SPDX-License-Identifier: MIT
// https://github.com/Gaap72/gaap72.github.io · gaap72-fp-c1f2d8ba8c

/*
 * Portafolio de Gaap72: cambio de idioma (es/en), enlaces de contacto y animaciones de entrada.
 * Sin dependencias ni peticiones de red. Solo se guarda el idioma elegido en localStorage.
 */
(function () {
  'use strict';

  var IDIOMAS = ['es', 'en'];
  var CLAVE_IDIOMA = 'idioma';
  // Atributo con la clave de traducción -> atributo HTML que se rellena.
  var ATRIBUTOS = {
    'data-i18n-alt': 'alt',
    'data-i18n-aria': 'aria-label',
    'data-i18n-content': 'content'
  };

  function leerJSON(id) {
    var nodo = document.getElementById(id);
    if (!nodo) return null;
    try {
      return JSON.parse(nodo.textContent);
    } catch (error) {
      return null;
    }
  }

  var textos = leerJSON('textos');
  var contacto = leerJSON('config-contacto') || {};

  /* ---------- Idioma ---------- */

  function leerIdiomaGuardado() {
    try {
      return window.localStorage.getItem(CLAVE_IDIOMA);
    } catch (error) {
      return null; // almacenamiento bloqueado: se usa el idioma por defecto
    }
  }

  function guardarIdioma(idioma) {
    try {
      window.localStorage.setItem(CLAVE_IDIOMA, idioma);
    } catch (error) {
      /* sin almacenamiento: la elección dura solo esta visita */
    }
  }

  function idiomaInicial() {
    // ?lang=en permite compartir el enlace directamente en inglés.
    var deEnlace = new URLSearchParams(window.location.search).get('lang');
    if (IDIOMAS.indexOf(deEnlace) !== -1) return deEnlace;
    var guardado = leerIdiomaGuardado();
    return IDIOMAS.indexOf(guardado) !== -1 ? guardado : 'es';
  }

  function aplicarIdioma(idioma) {
    if (!textos || !textos[idioma]) return;
    var t = textos[idioma];

    document.documentElement.lang = idioma;

    document.querySelectorAll('[data-i18n]').forEach(function (elemento) {
      var valor = t[elemento.getAttribute('data-i18n')];
      if (typeof valor === 'string') elemento.textContent = valor;
    });

    Object.keys(ATRIBUTOS).forEach(function (origen) {
      document.querySelectorAll('[' + origen + ']').forEach(function (elemento) {
        var valor = t[elemento.getAttribute(origen)];
        if (typeof valor === 'string') elemento.setAttribute(ATRIBUTOS[origen], valor);
      });
    });

    // El botón muestra el otro idioma, escrito en ese idioma.
    var boton = document.getElementById('cambiar-idioma');
    if (boton) boton.setAttribute('lang', idioma === 'es' ? 'en' : 'es');
  }

  function prepararIdioma() {
    var actual = idiomaInicial();
    if (actual !== 'es') aplicarIdioma(actual);

    var boton = document.getElementById('cambiar-idioma');
    if (!boton) return;
    boton.addEventListener('click', function () {
      actual = actual === 'es' ? 'en' : 'es';
      aplicarIdioma(actual);
      guardarIdioma(actual);
    });
  }

  /* ---------- Contacto ---------- */

  function estaPendiente(valor) {
    return !valor || valor.indexOf('PENDIENTE') !== -1;
  }

  function mostrarContacto(id, href, texto) {
    var item = document.getElementById(id);
    if (!item) return;
    var enlace = item.querySelector('a');
    var valor = item.querySelector('.contacto-valor');
    enlace.setAttribute('href', href);
    if (valor) valor.textContent = texto;
    item.hidden = false;
  }

  function prepararContacto() {
    var correo = String(contacto.correo || '').trim();
    var linkedin = String(contacto.linkedin || '').trim();

    if (!estaPendiente(correo) && correo.indexOf('@') > 0) {
      mostrarContacto('contacto-correo', 'mailto:' + correo, correo);
    }
    if (!estaPendiente(linkedin) && /^https:\/\//.test(linkedin)) {
      var legible = linkedin.replace(/^https:\/\/(www\.)?/, '').replace(/\/$/, '');
      mostrarContacto('contacto-linkedin', linkedin, legible);
    }
  }

  /* ---------- Animaciones de entrada ---------- */

  function prepararAnimaciones() {
    var reducir = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reducir || !('IntersectionObserver' in window)) return;

    var observador = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (entrada) {
        if (!entrada.isIntersecting) return;
        entrada.target.classList.add('visible');
        observador.unobserve(entrada.target);
      });
    }, { rootMargin: '0px 0px -6% 0px' });

    document.documentElement.classList.add('con-animacion');
    document.querySelectorAll('.aparecer').forEach(function (elemento) {
      observador.observe(elemento);
    });
  }

  prepararIdioma();
  prepararContacto();
  prepararAnimaciones();
})();

// Crédito de autoría en la consola.
console.info('gaap72.github.io · © 2026 Gaap72 · https://github.com/Gaap72/gaap72.github.io · gaap72-fp-c1f2d8ba8c');
